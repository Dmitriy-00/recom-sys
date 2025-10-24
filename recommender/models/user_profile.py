"""User profile model with cognitive style and preferences."""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class CognitiveStyle(str, Enum):
    """User's cognitive processing style."""
    VISUAL = "visual"  # Slow montage, high visual complexity
    ANALYTICAL = "analytical"  # High narrative complexity, multiple POVs
    EMPATHETIC = "empathetic"  # Deep characters, emotional trajectories
    KINESTHETIC = "kinesthetic"  # Fast pace, high player agency


class UserPreferences(BaseModel):
    """User's structural preferences."""

    # Movie preferences
    preferred_asl_min: Optional[float] = Field(None, ge=0, le=15)
    preferred_asl_max: Optional[float] = Field(None, ge=0, le=15)
    preferred_color_palette: Optional[str] = None
    preferred_intensity_min: Optional[float] = Field(None, ge=1, le=10)
    preferred_intensity_max: Optional[float] = Field(None, ge=1, le=10)

    # Book preferences
    preferred_complexity_min: Optional[float] = Field(None, ge=1, le=10)
    preferred_complexity_max: Optional[float] = Field(None, ge=1, le=10)
    preferred_tempo_min: Optional[float] = Field(None, ge=1, le=10)
    preferred_tempo_max: Optional[float] = Field(None, ge=1, le=10)

    # Game preferences
    preferred_agency_min: Optional[float] = Field(None, ge=1, le=10)
    preferred_agency_max: Optional[float] = Field(None, ge=1, le=10)

    # Common
    max_emotional_load: float = Field(default=10.0, ge=1, le=10, description="Max emotional heaviness")
    preferred_duration_min: Optional[int] = Field(None, ge=1)
    preferred_duration_max: Optional[int] = Field(None, ge=1)

    class Config:
        json_schema_extra = {
            "example": {
                "preferred_asl_min": 4.0,
                "preferred_asl_max": 8.0,
                "preferred_complexity_min": 6.0,
                "preferred_complexity_max": 9.0,
                "max_emotional_load": 8.0
            }
        }


class UserProfile(BaseModel):
    """User profile with cognitive style and learning history."""

    id: Optional[str] = None
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[str] = None

    # Cognitive profile
    cognitive_style: CognitiveStyle
    structural_preferences: UserPreferences = Field(default_factory=UserPreferences)

    # Content interests
    favorite_concepts: List[str] = Field(default_factory=list)
    favorite_topics: List[str] = Field(default_factory=list)
    worldview: str = Field(default="", description="User's current worldview/perspective")

    # Learning goals
    learning_goals: List[str] = Field(default_factory=list)
    target_transformation_areas: List[str] = Field(default_factory=list)

    # History and progress
    completed_materials: List[str] = Field(default_factory=list, description="IDs of completed materials")
    in_progress_materials: List[str] = Field(default_factory=list, description="IDs of materials in progress")
    skipped_materials: List[str] = Field(default_factory=list, description="IDs of skipped materials")

    # Ratings given by user
    material_ratings: Dict[str, float] = Field(default_factory=dict, description="material_id -> rating")

    # Triggers and constraints
    avoided_triggers: List[str] = Field(default_factory=list)
    current_emotional_capacity: float = Field(default=10.0, ge=1, le=10)

    # Metrics
    transformation_score: float = Field(default=0.0, ge=0, le=100, description="Overall transformation progress")
    critical_thinking_score: float = Field(default=0.0, ge=0, le=100)
    media_literacy_score: float = Field(default=0.0, ge=0, le=100)

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_active_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "cognitive_style": "analytical",
                "structural_preferences": {
                    "preferred_complexity_min": 7.0,
                    "preferred_complexity_max": 10.0,
                    "max_emotional_load": 8.0
                },
                "favorite_concepts": ["determinism", "consciousness", "ethics"],
                "learning_goals": ["improve-critical-thinking", "understand-philosophy"],
                "worldview": "scientific-rationalism"
            }
        }

    def get_completion_rate(self) -> float:
        """Calculate completion rate for materials."""
        total = len(self.completed_materials) + len(self.skipped_materials)
        if total == 0:
            return 0.0
        return len(self.completed_materials) / total

    def update_from_completion(self, material_id: str, rating: float, transformation_delta: float):
        """Update profile after completing a material."""
        if material_id in self.in_progress_materials:
            self.in_progress_materials.remove(material_id)
        if material_id not in self.completed_materials:
            self.completed_materials.append(material_id)

        self.material_ratings[material_id] = rating
        self.transformation_score = min(100.0, self.transformation_score + transformation_delta)
        self.updated_at = datetime.utcnow()
        self.last_active_at = datetime.utcnow()

    def skip_material(self, material_id: str):
        """Mark material as skipped."""
        if material_id in self.in_progress_materials:
            self.in_progress_materials.remove(material_id)
        if material_id not in self.skipped_materials:
            self.skipped_materials.append(material_id)
        self.updated_at = datetime.utcnow()

    @staticmethod
    def get_default_preferences_for_style(style: CognitiveStyle) -> UserPreferences:
        """Get default structural preferences based on cognitive style."""
        defaults = {
            CognitiveStyle.VISUAL: UserPreferences(
                preferred_asl_min=5.0,
                preferred_asl_max=8.0,
                preferred_complexity_min=5.0,
                preferred_complexity_max=8.0
            ),
            CognitiveStyle.ANALYTICAL: UserPreferences(
                preferred_asl_min=4.0,
                preferred_asl_max=10.0,
                preferred_complexity_min=7.0,
                preferred_complexity_max=10.0
            ),
            CognitiveStyle.EMPATHETIC: UserPreferences(
                preferred_asl_min=4.0,
                preferred_asl_max=7.0,
                preferred_complexity_min=5.0,
                preferred_complexity_max=9.0,
                preferred_intensity_min=6.0,
                preferred_intensity_max=10.0
            ),
            CognitiveStyle.KINESTHETIC: UserPreferences(
                preferred_asl_min=2.0,
                preferred_asl_max=4.0,
                preferred_agency_min=7.0,
                preferred_agency_max=10.0,
                preferred_tempo_min=7.0,
                preferred_tempo_max=10.0
            ),
        }
        return defaults.get(style, UserPreferences())
