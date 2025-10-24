"""Program model for personalized learning paths."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

from .material import MaterialType


class ProgramStep(BaseModel):
    """A single step in a learning program."""

    step_number: int = Field(..., ge=1)
    material_id: str
    material_title: str
    material_type: MaterialType

    # Why this material at this step
    reasoning: str = Field(..., description="Why this material is recommended at this position")

    # Scores
    content_fit_score: float = Field(..., ge=0, le=1)
    structural_fit_score: float = Field(..., ge=0, le=1)
    transformative_score: float = Field(..., ge=0, le=1)
    overall_score: float = Field(..., ge=0, le=1)

    # Status
    completed: bool = Field(default=False)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    user_rating: Optional[float] = Field(None, ge=1, le=10)

    # Reflection prompts
    pre_reflection_questions: List[str] = Field(default_factory=list)
    post_reflection_questions: List[str] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "step_number": 1,
                "material_id": "arrival_2016",
                "material_title": "Arrival",
                "material_type": "movie",
                "reasoning": "Introduces core concept of linguistic relativity with medium complexity",
                "content_fit_score": 0.85,
                "structural_fit_score": 0.78,
                "transformative_score": 0.82,
                "overall_score": 0.817,
                "pre_reflection_questions": [
                    "What do you think about the relationship between language and thought?"
                ],
                "post_reflection_questions": [
                    "How did the movie change your perspective on time and causality?"
                ]
            }
        }


class Program(BaseModel):
    """A personalized learning program."""

    id: Optional[str] = None
    user_id: str
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10, max_length=2000)

    # Learning objectives
    target_concepts: List[str] = Field(default_factory=list)
    target_transformation_areas: List[str] = Field(default_factory=list)

    # Program structure
    steps: List[ProgramStep] = Field(default_factory=list)
    total_duration_minutes: int = Field(default=0, ge=0)

    # Optimization parameters
    modality_balance: str = Field(default="mixed", description="e.g., 'movie-heavy', 'book-heavy', 'mixed'")
    complexity_progression: str = Field(default="gradual", description="e.g., 'gradual', 'steep', 'adaptive'")
    emotional_pacing: str = Field(default="balanced", description="e.g., 'intense', 'balanced', 'gentle'")

    # Progress tracking
    current_step: int = Field(default=1, ge=1)
    completed_steps: int = Field(default=0, ge=0)
    overall_progress: float = Field(default=0.0, ge=0, le=1)

    # Metrics
    expected_transformation_gain: float = Field(default=0.0, ge=0, le=100)
    actual_transformation_gain: float = Field(default=0.0, ge=0, le=100)

    # Status
    is_active: bool = Field(default=True)
    started_at: Optional[datetime] = None
    estimated_completion_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "title": "Introduction to Determinism and Free Will",
                "description": "A curated program exploring the philosophical tension between determinism and free will",
                "target_concepts": ["determinism", "free-will", "causality"],
                "steps": [],
                "total_duration_minutes": 720,
                "expected_transformation_gain": 15.0
            }
        }

    def get_next_step(self) -> Optional[ProgramStep]:
        """Get the next incomplete step."""
        for step in self.steps:
            if not step.completed:
                return step
        return None

    def complete_step(self, step_number: int, rating: float):
        """Mark a step as completed."""
        for step in self.steps:
            if step.step_number == step_number:
                step.completed = True
                step.completed_at = datetime.utcnow()
                step.user_rating = rating
                self.completed_steps += 1
                self.current_step = min(step_number + 1, len(self.steps))
                self.overall_progress = self.completed_steps / len(self.steps) if self.steps else 0
                self.updated_at = datetime.utcnow()
                break

    def calculate_average_rating(self) -> Optional[float]:
        """Calculate average user rating for completed steps."""
        ratings = [step.user_rating for step in self.steps if step.user_rating is not None]
        if not ratings:
            return None
        return sum(ratings) / len(ratings)

    def estimate_remaining_time(self) -> int:
        """Estimate remaining time in minutes."""
        remaining_steps = [step for step in self.steps if not step.completed]
        # This would need access to Material objects to get actual durations
        # For now, return a simple estimate
        return len(remaining_steps) * 120  # Assume 2 hours per step

    def get_completion_rate(self) -> float:
        """Get program completion rate."""
        if not self.steps:
            return 0.0
        return self.completed_steps / len(self.steps)
