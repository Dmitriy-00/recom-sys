"""Scoring modules for content, structural, and transformative fit."""

from typing import List, Set
import numpy as np

from ..models import Material, UserProfile, CognitiveStyle


class ContentScorer:
    """Scores content fit based on concepts, topics, and perspective."""

    @staticmethod
    def calculate_score(material: Material, user: UserProfile) -> float:
        """
        Calculate content fit score (0-1).

        Weighs:
        - Concept overlap: 50%
        - Topic overlap: 30%
        - Perspective alignment: 20%
        """
        concept_score = ContentScorer._calculate_overlap(
            set(material.concepts),
            set(user.favorite_concepts)
        )

        topic_score = ContentScorer._calculate_overlap(
            set(material.topics),
            set(user.favorite_topics)
        )

        # Perspective is harder to quantify - for now, simple keyword match
        perspective_score = 0.5  # Default neutral
        if user.worldview and material.perspective:
            # Simple keyword overlap
            user_keywords = set(user.worldview.lower().split('-'))
            material_keywords = set(material.perspective.lower().split('-'))
            if user_keywords & material_keywords:
                perspective_score = 0.8
            else:
                perspective_score = 0.3

        total_score = (
            concept_score * 0.5 +
            topic_score * 0.3 +
            perspective_score * 0.2
        )

        return min(1.0, max(0.0, total_score))

    @staticmethod
    def _calculate_overlap(set1: Set[str], set2: Set[str]) -> float:
        """Calculate Jaccard similarity between two sets."""
        if not set1 or not set2:
            return 0.0

        intersection = len(set1 & set2)
        union = len(set1 | set2)

        if union == 0:
            return 0.0

        return intersection / union


class StructuralScorer:
    """Scores structural fit based on user's cognitive style and preferences."""

    @staticmethod
    def calculate_score(material: Material, user: UserProfile) -> float:
        """
        Calculate structural fit score (0-1).

        Different weights for different material types and cognitive styles.
        """
        params = material.structural_params
        prefs = user.structural_preferences
        style = user.cognitive_style

        score = 0.0
        weight_sum = 0.0

        # Movie-specific scoring
        if material.material_type.value == "movie" and params.asl is not None:
            asl_score = StructuralScorer._score_range(
                params.asl,
                prefs.preferred_asl_min,
                prefs.preferred_asl_max,
                *StructuralScorer._get_default_asl_range(style)
            )
            score += asl_score * 0.4
            weight_sum += 0.4

            # Color palette matching
            if params.color_palette and prefs.preferred_color_palette:
                if params.color_palette == prefs.preferred_color_palette:
                    score += 1.0 * 0.2
                else:
                    score += 0.3 * 0.2
                weight_sum += 0.2

        # Book-specific scoring
        if material.material_type.value == "book":
            if params.complexity is not None:
                complexity_score = StructuralScorer._score_range(
                    params.complexity,
                    prefs.preferred_complexity_min,
                    prefs.preferred_complexity_max,
                    *StructuralScorer._get_default_complexity_range(style)
                )
                score += complexity_score * 0.4
                weight_sum += 0.4

            if params.tempo is not None:
                tempo_score = StructuralScorer._score_range(
                    params.tempo,
                    prefs.preferred_tempo_min,
                    prefs.preferred_tempo_max,
                    *StructuralScorer._get_default_tempo_range(style)
                )
                score += tempo_score * 0.3
                weight_sum += 0.3

        # Game-specific scoring
        if material.material_type.value == "game" and params.player_agency is not None:
            agency_score = StructuralScorer._score_range(
                params.player_agency,
                prefs.preferred_agency_min,
                prefs.preferred_agency_max,
                *StructuralScorer._get_default_agency_range(style)
            )
            score += agency_score * 0.5
            weight_sum += 0.5

        # Common: intensity
        if params.intensity is not None:
            intensity_score = StructuralScorer._score_range(
                params.intensity,
                prefs.preferred_intensity_min,
                prefs.preferred_intensity_max,
                1.0, 10.0  # Full range acceptable
            )
            score += intensity_score * 0.2
            weight_sum += 0.2

        # Normalize by actual weights used
        if weight_sum > 0:
            return score / weight_sum
        else:
            return 0.5  # Default neutral score

    @staticmethod
    def _score_range(value: float, pref_min: float | None, pref_max: float | None,
                     default_min: float, default_max: float) -> float:
        """Score a value against preferred and default ranges."""
        min_val = pref_min if pref_min is not None else default_min
        max_val = pref_max if pref_max is not None else default_max

        if min_val <= value <= max_val:
            return 1.0
        elif value < min_val:
            # Penalize based on distance from range
            distance = min_val - value
            return max(0.0, 1.0 - (distance / min_val * 0.5))
        else:  # value > max_val
            distance = value - max_val
            return max(0.0, 1.0 - (distance / (10.0 - max_val) * 0.5))

    @staticmethod
    def _get_default_asl_range(style: CognitiveStyle) -> tuple[float, float]:
        """Get default ASL range for cognitive style."""
        ranges = {
            CognitiveStyle.VISUAL: (5.0, 8.0),
            CognitiveStyle.ANALYTICAL: (4.0, 10.0),
            CognitiveStyle.EMPATHETIC: (4.0, 7.0),
            CognitiveStyle.KINESTHETIC: (2.0, 4.0),
        }
        return ranges.get(style, (3.0, 8.0))

    @staticmethod
    def _get_default_complexity_range(style: CognitiveStyle) -> tuple[float, float]:
        """Get default complexity range for cognitive style."""
        ranges = {
            CognitiveStyle.VISUAL: (5.0, 8.0),
            CognitiveStyle.ANALYTICAL: (7.0, 10.0),
            CognitiveStyle.EMPATHETIC: (5.0, 9.0),
            CognitiveStyle.KINESTHETIC: (4.0, 7.0),
        }
        return ranges.get(style, (5.0, 8.0))

    @staticmethod
    def _get_default_tempo_range(style: CognitiveStyle) -> tuple[float, float]:
        """Get default tempo range for cognitive style."""
        ranges = {
            CognitiveStyle.VISUAL: (4.0, 7.0),
            CognitiveStyle.ANALYTICAL: (3.0, 7.0),
            CognitiveStyle.EMPATHETIC: (4.0, 7.0),
            CognitiveStyle.KINESTHETIC: (7.0, 10.0),
        }
        return ranges.get(style, (4.0, 7.0))

    @staticmethod
    def _get_default_agency_range(style: CognitiveStyle) -> tuple[float, float]:
        """Get default agency range for cognitive style."""
        ranges = {
            CognitiveStyle.VISUAL: (5.0, 8.0),
            CognitiveStyle.ANALYTICAL: (6.0, 9.0),
            CognitiveStyle.EMPATHETIC: (5.0, 8.0),
            CognitiveStyle.KINESTHETIC: (7.0, 10.0),
        }
        return ranges.get(style, (5.0, 8.0))


class TransformativeScorer:
    """Scores transformative potential."""

    @staticmethod
    def calculate_score(material: Material, user: UserProfile) -> float:
        """
        Calculate transformative potential score (0-1).

        Considers:
        - Intrinsic transformative potential: 50%
        - Alignment with user's transformation goals: 30%
        - Appropriate challenge level: 20%
        """
        # Intrinsic transformative potential (normalized to 0-1)
        intrinsic_score = material.calculate_transformative_score() / 10.0

        # Goal alignment
        goal_score = TransformativeScorer._calculate_goal_alignment(material, user)

        # Challenge level - should be challenging but not overwhelming
        challenge_score = TransformativeScorer._calculate_challenge_level(material, user)

        total_score = (
            intrinsic_score * 0.5 +
            goal_score * 0.3 +
            challenge_score * 0.2
        )

        return min(1.0, max(0.0, total_score))

    @staticmethod
    def _calculate_goal_alignment(material: Material, user: UserProfile) -> float:
        """Calculate how well material aligns with user's transformation goals."""
        if not user.target_transformation_areas:
            return 0.5  # Neutral if no specific goals

        # Check if material concepts overlap with transformation areas
        material_areas = set(material.concepts + material.topics)
        target_areas = set(user.target_transformation_areas)

        overlap = len(material_areas & target_areas)
        if overlap > 0:
            return min(1.0, overlap / len(target_areas) + 0.3)
        else:
            return 0.3  # Small base score even without direct overlap

    @staticmethod
    def _calculate_challenge_level(material: Material, user: UserProfile) -> float:
        """
        Calculate if the challenge level is appropriate.

        Material should challenge but not overwhelm based on user's current level.
        """
        user_level = user.transformation_score / 10.0  # Normalize to 0-10 scale

        # Ideal challenge is +1 to +2 from current level
        material_level = material.transformative_potential

        difference = material_level - user_level

        if 1.0 <= difference <= 2.5:
            return 1.0  # Perfect challenge zone
        elif 0 <= difference < 1.0:
            return 0.7  # Slightly easy but still good
        elif 2.5 < difference <= 4.0:
            return 0.6  # Challenging but maybe too much
        elif difference > 4.0:
            return 0.3  # Too difficult
        else:  # difference < 0
            return 0.4  # Too easy, but still has value

    @staticmethod
    def check_emotional_capacity(material: Material, user: UserProfile) -> bool:
        """Check if user has emotional capacity for this material."""
        return material.emotional_load <= user.current_emotional_capacity

    @staticmethod
    def check_triggers(material: Material, user: UserProfile) -> bool:
        """Check if material contains any of user's avoided triggers."""
        if not user.avoided_triggers:
            return True

        material_triggers = set(t.lower() for t in material.triggers)
        user_triggers = set(t.lower() for t in user.avoided_triggers)

        return len(material_triggers & user_triggers) == 0
