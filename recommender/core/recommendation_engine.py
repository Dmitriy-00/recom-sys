"""Main recommendation engine."""

from typing import List, Optional, Dict, Tuple
import logging

from ..models import Material, UserProfile, Program, ProgramStep, MaterialType
from .scoring import ContentScorer, StructuralScorer, TransformativeScorer

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Main recommendation engine combining content, structural, and transformative scoring.

    Score Formula: 0.4 × Content_Fit + 0.4 × Structural_Fit + 0.2 × Transformative_Potential
    """

    def __init__(
        self,
        content_weight: float = 0.4,
        structural_weight: float = 0.4,
        transformative_weight: float = 0.2
    ):
        """
        Initialize the recommendation engine.

        Args:
            content_weight: Weight for content fit (default 0.4)
            structural_weight: Weight for structural fit (default 0.4)
            transformative_weight: Weight for transformative potential (default 0.2)
        """
        self.content_weight = content_weight
        self.structural_weight = structural_weight
        self.transformative_weight = transformative_weight

        self.content_scorer = ContentScorer()
        self.structural_scorer = StructuralScorer()
        self.transformative_scorer = TransformativeScorer()

    def score_material(
        self,
        material: Material,
        user: UserProfile,
        exclude_triggers: bool = True
    ) -> Optional[Tuple[float, Dict[str, float]]]:
        """
        Score a material for a user.

        Args:
            material: The material to score
            user: The user profile
            exclude_triggers: If True, return None for materials with user's triggers

        Returns:
            Tuple of (overall_score, score_breakdown) or None if filtered out
        """
        # Check filters first
        if exclude_triggers:
            if not self.transformative_scorer.check_triggers(material, user):
                logger.info(f"Material {material.title} filtered out due to triggers")
                return None

            if not self.transformative_scorer.check_emotional_capacity(material, user):
                logger.info(f"Material {material.title} filtered out due to emotional capacity")
                return None

        # Check if already completed
        if material.id and material.id in user.completed_materials:
            logger.info(f"Material {material.title} already completed by user")
            return None

        # Calculate component scores
        content_score = self.content_scorer.calculate_score(material, user)
        structural_score = self.structural_scorer.calculate_score(material, user)
        transformative_score = self.transformative_scorer.calculate_score(material, user)

        # Calculate overall score
        overall_score = (
            content_score * self.content_weight +
            structural_score * self.structural_weight +
            transformative_score * self.transformative_weight
        )

        score_breakdown = {
            "content_fit": content_score,
            "structural_fit": structural_score,
            "transformative_potential": transformative_score,
            "overall": overall_score
        }

        return overall_score, score_breakdown

    def recommend_materials(
        self,
        materials: List[Material],
        user: UserProfile,
        top_k: int = 10,
        exclude_triggers: bool = True,
        min_score: float = 0.4
    ) -> List[Tuple[Material, float, Dict[str, float]]]:
        """
        Recommend top-k materials for a user.

        Args:
            materials: List of candidate materials
            user: User profile
            top_k: Number of recommendations to return
            exclude_triggers: Filter out materials with user's triggers
            min_score: Minimum score threshold

        Returns:
            List of (material, score, breakdown) tuples, sorted by score descending
        """
        scored_materials = []

        for material in materials:
            result = self.score_material(material, user, exclude_triggers)
            if result is not None:
                score, breakdown = result
                if score >= min_score:
                    scored_materials.append((material, score, breakdown))

        # Sort by score descending
        scored_materials.sort(key=lambda x: x[1], reverse=True)

        return scored_materials[:top_k]

    def recommend_single(
        self,
        materials: List[Material],
        user: UserProfile,
        exclude_triggers: bool = True
    ) -> Optional[Tuple[Material, float, Dict[str, float]]]:
        """
        Recommend a single best material for a user.

        Args:
            materials: List of candidate materials
            user: User profile
            exclude_triggers: Filter out materials with user's triggers

        Returns:
            Tuple of (material, score, breakdown) or None if no suitable material
        """
        recommendations = self.recommend_materials(
            materials, user, top_k=1, exclude_triggers=exclude_triggers
        )

        if recommendations:
            return recommendations[0]
        return None

    def find_similar_materials(
        self,
        target_material: Material,
        candidate_materials: List[Material],
        top_k: int = 5,
        similarity_threshold: float = 0.6
    ) -> List[Tuple[Material, float]]:
        """
        Find materials similar to a target material.

        Uses content and structural similarity (not user-specific).

        Args:
            target_material: The material to find similar items for
            candidate_materials: List of candidates
            top_k: Number of similar materials to return
            similarity_threshold: Minimum similarity score

        Returns:
            List of (material, similarity_score) tuples
        """
        similar_materials = []

        for material in candidate_materials:
            if material.id == target_material.id:
                continue

            # Content similarity (concepts and topics)
            content_sim = self._calculate_content_similarity(target_material, material)

            # Structural similarity
            structural_sim = self._calculate_structural_similarity(target_material, material)

            # Combined similarity (equal weights)
            similarity = (content_sim + structural_sim) / 2

            if similarity >= similarity_threshold:
                similar_materials.append((material, similarity))

        # Sort by similarity descending
        similar_materials.sort(key=lambda x: x[1], reverse=True)

        return similar_materials[:top_k]

    def _calculate_content_similarity(self, mat1: Material, mat2: Material) -> float:
        """Calculate content similarity between two materials."""
        concepts_sim = self.content_scorer._calculate_overlap(
            set(mat1.concepts), set(mat2.concepts)
        )
        topics_sim = self.content_scorer._calculate_overlap(
            set(mat1.topics), set(mat2.topics)
        )
        return (concepts_sim + topics_sim) / 2

    def _calculate_structural_similarity(self, mat1: Material, mat2: Material) -> float:
        """Calculate structural similarity between two materials."""
        if mat1.material_type != mat2.material_type:
            return 0.3  # Different types, low similarity

        p1 = mat1.structural_params
        p2 = mat2.structural_params

        similarities = []

        # Compare relevant parameters based on type
        if mat1.material_type == MaterialType.MOVIE:
            if p1.asl is not None and p2.asl is not None:
                similarities.append(1.0 - abs(p1.asl - p2.asl) / 10.0)
            if p1.color_palette and p2.color_palette:
                similarities.append(1.0 if p1.color_palette == p2.color_palette else 0.3)

        elif mat1.material_type == MaterialType.BOOK:
            if p1.complexity is not None and p2.complexity is not None:
                similarities.append(1.0 - abs(p1.complexity - p2.complexity) / 10.0)
            if p1.tempo is not None and p2.tempo is not None:
                similarities.append(1.0 - abs(p1.tempo - p2.tempo) / 10.0)

        elif mat1.material_type == MaterialType.GAME:
            if p1.player_agency is not None and p2.player_agency is not None:
                similarities.append(1.0 - abs(p1.player_agency - p2.player_agency) / 10.0)

        if similarities:
            return sum(similarities) / len(similarities)
        else:
            return 0.5  # Default neutral
