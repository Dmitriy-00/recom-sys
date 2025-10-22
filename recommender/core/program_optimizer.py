"""Program optimizer for creating optimal learning sequences."""

from typing import List, Optional, Dict
import logging
from datetime import datetime, timedelta

from ..models import Material, UserProfile, Program, ProgramStep, MaterialType
from .recommendation_engine import RecommendationEngine

logger = logging.getLogger(__name__)


class ProgramOptimizer:
    """
    Optimizes sequences of materials for maximum transformative effect.

    Key strategies:
    - Modality alternation (movie → book → game)
    - Emotional pacing (high → low → high)
    - Complexity progression (+0 to +2 per step)
    """

    def __init__(self, recommendation_engine: Optional[RecommendationEngine] = None):
        """Initialize the program optimizer."""
        self.engine = recommendation_engine or RecommendationEngine()

    def create_program(
        self,
        user: UserProfile,
        materials: List[Material],
        target_concepts: List[str],
        program_length: int = 5,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Program:
        """
        Create an optimized learning program for a user.

        Args:
            user: User profile
            materials: Available materials
            target_concepts: Concepts to cover in the program
            program_length: Number of materials in the program
            title: Program title
            description: Program description

        Returns:
            Optimized Program
        """
        # Filter materials relevant to target concepts
        relevant_materials = self._filter_relevant_materials(materials, target_concepts)

        if not relevant_materials:
            logger.warning("No relevant materials found for target concepts")
            relevant_materials = materials

        # Score all materials
        scored_materials = []
        for material in relevant_materials:
            result = self.engine.score_material(material, user)
            if result is not None:
                score, breakdown = result
                scored_materials.append((material, score, breakdown))

        if not scored_materials:
            raise ValueError("No suitable materials found for user")

        # Sort by score
        scored_materials.sort(key=lambda x: x[1], reverse=True)

        # Select and order materials
        selected_steps = self._optimize_sequence(
            scored_materials[:program_length * 3],  # Consider top 3x candidates
            user,
            program_length
        )

        # Calculate total duration
        total_duration = sum(
            step.material.duration_minutes or 120
            for step, _, _ in selected_steps
        )

        # Create program
        program = Program(
            user_id=user.id or user.username,
            title=title or f"Learning Path: {', '.join(target_concepts[:3])}",
            description=description or f"Personalized program covering {', '.join(target_concepts)}",
            target_concepts=target_concepts,
            target_transformation_areas=user.target_transformation_areas,
            steps=[],
            total_duration_minutes=total_duration,
            expected_transformation_gain=self._estimate_transformation_gain(selected_steps)
        )

        # Add steps
        for i, (material, score, breakdown) in enumerate(selected_steps, 1):
            step = ProgramStep(
                step_number=i,
                material_id=material.id or material.title,
                material_title=material.title,
                material_type=material.material_type,
                reasoning=self._generate_reasoning(material, user, i, program_length),
                content_fit_score=breakdown["content_fit"],
                structural_fit_score=breakdown["structural_fit"],
                transformative_score=breakdown["transformative_potential"],
                overall_score=breakdown["overall"],
                pre_reflection_questions=self._generate_pre_questions(material, user),
                post_reflection_questions=self._generate_post_questions(material, user)
            )
            program.steps.append(step)

        return program

    def _filter_relevant_materials(
        self,
        materials: List[Material],
        target_concepts: List[str]
    ) -> List[Material]:
        """Filter materials relevant to target concepts."""
        relevant = []
        target_set = set(c.lower() for c in target_concepts)

        for material in materials:
            material_concepts = set(c.lower() for c in material.concepts)
            material_topics = set(t.lower() for t in material.topics)

            if target_set & (material_concepts | material_topics):
                relevant.append(material)

        return relevant

    def _optimize_sequence(
        self,
        scored_materials: List[tuple[Material, float, Dict[str, float]]],
        user: UserProfile,
        length: int
    ) -> List[tuple[Material, float, Dict[str, float]]]:
        """
        Optimize the sequence of materials.

        Strategies:
        1. Alternate modalities (movie/book/game)
        2. Manage emotional pacing
        3. Progress complexity gradually
        """
        selected = []
        remaining = list(scored_materials)

        current_complexity = user.transformation_score / 10.0
        last_modality = None
        emotional_load_budget = user.current_emotional_capacity

        for i in range(length):
            if not remaining:
                break

            # Find best next material considering constraints
            best_material = None
            best_score = -1
            best_idx = -1

            for idx, (material, score, breakdown) in enumerate(remaining):
                # Modality diversity bonus
                modality_bonus = 0.0
                if material.material_type != last_modality:
                    modality_bonus = 0.1

                # Complexity progression check
                material_complexity = material.transformative_potential
                complexity_diff = material_complexity - current_complexity

                if 0 <= complexity_diff <= 2.5:
                    complexity_bonus = 0.1
                elif complexity_diff < 0:
                    complexity_bonus = -0.05  # Slight penalty for too easy
                else:
                    complexity_bonus = -0.1  # Penalty for too hard

                # Emotional pacing check
                if material.emotional_load <= emotional_load_budget:
                    emotional_bonus = 0.05
                else:
                    emotional_bonus = -0.2  # Strong penalty for exceeding capacity

                # Calculate adjusted score
                adjusted_score = score + modality_bonus + complexity_bonus + emotional_bonus

                if adjusted_score > best_score:
                    best_score = adjusted_score
                    best_material = (material, score, breakdown)
                    best_idx = idx

            if best_material is None:
                logger.warning(f"Could not find suitable material for step {i+1}")
                break

            # Add to selected
            selected.append(best_material)
            remaining.pop(best_idx)

            # Update state
            material = best_material[0]
            last_modality = material.material_type
            current_complexity = material.transformative_potential

            # Emotional load recovery (assume some recovery between materials)
            emotional_load_budget = min(
                user.current_emotional_capacity,
                emotional_load_budget - material.emotional_load + 2.0
            )

        return selected

    def _estimate_transformation_gain(
        self,
        selected_steps: List[tuple[Material, float, Dict[str, float]]]
    ) -> float:
        """Estimate expected transformation gain from program."""
        total_gain = 0.0

        for material, score, breakdown in selected_steps:
            # Each material contributes based on its transformative score
            material_gain = breakdown["transformative_potential"] * 10.0
            # Diminishing returns for each subsequent material
            total_gain += material_gain * 0.8

        return min(100.0, total_gain)

    def _generate_reasoning(
        self,
        material: Material,
        user: UserProfile,
        step_number: int,
        total_steps: int
    ) -> str:
        """Generate reasoning for why this material is at this position."""
        reasons = []

        # Position reasoning
        if step_number == 1:
            reasons.append("Starting with foundational concepts")
        elif step_number == total_steps:
            reasons.append("Concluding with integrative perspective")
        else:
            reasons.append(f"Building on previous concepts (step {step_number} of {total_steps})")

        # Complexity reasoning
        complexity = material.transformative_potential
        if complexity < 5:
            reasons.append("accessible introduction")
        elif complexity < 7:
            reasons.append("moderate challenge level")
        else:
            reasons.append("advanced exploration")

        # Structural fit reasoning
        if material.material_type == MaterialType.MOVIE:
            reasons.append("visual medium for engagement")
        elif material.material_type == MaterialType.BOOK:
            reasons.append("deep textual analysis")
        elif material.material_type == MaterialType.GAME:
            reasons.append("interactive experience")

        return "; ".join(reasons).capitalize()

    def _generate_pre_questions(self, material: Material, user: UserProfile) -> List[str]:
        """Generate pre-consumption reflection questions."""
        questions = [
            f"What do you already know about {material.concepts[0] if material.concepts else 'this topic'}?",
            "What are your current beliefs on this subject?",
            f"What do you hope to learn from '{material.title}'?"
        ]
        return questions

    def _generate_post_questions(self, material: Material, user: UserProfile) -> List[str]:
        """Generate post-consumption reflection questions."""
        questions = [
            f"How did '{material.title}' challenge your existing beliefs?",
            "What was the most surprising insight you gained?",
            "How might you apply this perspective in your life?",
            "What questions remain unanswered for you?"
        ]
        return questions

    def adapt_program(
        self,
        program: Program,
        user: UserProfile,
        completed_step: ProgramStep
    ) -> Program:
        """
        Adapt program based on user's progress and feedback.

        Args:
            program: Current program
            user: Updated user profile
            completed_step: The step just completed

        Returns:
            Updated program (may have reordered or new steps)
        """
        # If user rating is low, might want to adjust difficulty
        if completed_step.user_rating and completed_step.user_rating < 5.0:
            logger.info(f"Low rating for step {completed_step.step_number}, may need adjustment")
            # Could implement logic to insert easier material or different modality

        # Update expected transformation gain based on actual progress
        if program.completed_steps > 0:
            avg_rating = program.calculate_average_rating()
            if avg_rating:
                # Adjust remaining steps' expectations
                adjustment_factor = avg_rating / 7.0  # 7.0 is "good" rating
                program.expected_transformation_gain *= adjustment_factor

        program.updated_at = datetime.utcnow()
        return program
