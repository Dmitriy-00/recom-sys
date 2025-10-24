"""Material model with structural parameters."""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, List
from pydantic import BaseModel, Field


class MaterialType(str, Enum):
    """Type of material."""
    MOVIE = "movie"
    BOOK = "book"
    GAME = "game"


class StructuralParams(BaseModel):
    """Structural parameters for materials.

    Different parameters are relevant for different material types:
    - Movies: asl, color_palette, emotional_trajectory, composition
    - Books: tempo, metaphor_density, complexity, narration_type
    - Games: player_agency, branching, moral_ambiguity
    """

    # Movie-specific
    asl: Optional[float] = Field(None, ge=0, le=15, description="Average Shot Length in seconds (2-10 typical)")
    color_palette: Optional[str] = Field(None, description="cold/warm/neutral")
    emotional_trajectory: Optional[str] = Field(None, description="e.g., 'low-high-catharsis'")
    composition: Optional[str] = Field(None, description="e.g., 'symmetric', 'rule-of-thirds'")

    # Book-specific
    tempo: Optional[float] = Field(None, ge=1, le=10, description="Pacing speed (1-10)")
    metaphor_density: Optional[float] = Field(None, ge=1, le=10, description="Level of abstraction (1-10)")
    complexity: Optional[float] = Field(None, ge=1, le=10, description="Sentence complexity (1-10)")
    narration_type: Optional[str] = Field(None, description="e.g., '1st-person', '3rd-person', 'multiple-pov'")

    # Game-specific
    player_agency: Optional[float] = Field(None, ge=1, le=10, description="Freedom of choice (1-10)")
    branching: Optional[int] = Field(None, ge=0, description="Number of meaningful choices")
    moral_ambiguity: Optional[float] = Field(None, ge=1, le=10, description="Grayness of choices (1-10)")

    # Common
    intensity: Optional[float] = Field(None, ge=1, le=10, description="Emotional intensity (1-10)")

    class Config:
        json_schema_extra = {
            "example": {
                "asl": 5.5,
                "color_palette": "cold",
                "emotional_trajectory": "low-high-catharsis",
                "intensity": 8.0
            }
        }


class Material(BaseModel):
    """A piece of transformative content (movie, book, or game)."""

    id: Optional[str] = None
    title: str = Field(..., min_length=1, max_length=500)
    material_type: MaterialType
    description: str = Field(..., min_length=10, max_length=5000)

    # Content parameters (40%)
    concepts: List[str] = Field(default_factory=list, description="Key concepts/themes")
    topics: List[str] = Field(default_factory=list, description="Main topics")
    perspective: str = Field(..., description="Worldview/perspective presented")

    # Structural parameters (40%)
    structural_params: StructuralParams

    # Transformative parameters (20%)
    worldview_challenge: float = Field(..., ge=1, le=10, description="How much it challenges beliefs (1-10)")
    critical_thinking: float = Field(..., ge=1, le=10, description="Encourages critical thinking (1-10)")
    transformative_potential: float = Field(..., ge=1, le=10, description="Overall transformation potential (1-10)")

    # Metadata
    author_director: Optional[str] = None
    year: Optional[int] = Field(None, ge=1800, le=2100)
    duration_minutes: Optional[int] = Field(None, ge=1, description="Duration for movies/games, avg reading time for books")
    language: str = Field(default="en")

    # Ratings and usage
    expert_rating: Optional[float] = Field(None, ge=1, le=10)
    user_ratings: List[float] = Field(default_factory=list)
    completion_count: int = Field(default=0, ge=0)

    # Triggers and warnings
    triggers: List[str] = Field(default_factory=list, description="Content warnings")
    emotional_load: float = Field(..., ge=1, le=10, description="Emotional intensity/heaviness (1-10)")

    # Vector embedding for semantic search
    embedding: Optional[List[float]] = Field(None, description="Vector embedding for content")

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Arrival",
                "material_type": "movie",
                "description": "A linguist works with the military to communicate with alien lifeforms...",
                "concepts": ["language", "time-perception", "determinism"],
                "topics": ["communication", "alien-contact", "linguistics"],
                "perspective": "deterministic-optimism",
                "structural_params": {
                    "asl": 6.5,
                    "color_palette": "cold",
                    "emotional_trajectory": "contemplative-cathartic",
                    "intensity": 7.0
                },
                "worldview_challenge": 8.5,
                "critical_thinking": 9.0,
                "transformative_potential": 8.7,
                "author_director": "Denis Villeneuve",
                "year": 2016,
                "duration_minutes": 116,
                "emotional_load": 7.5
            }
        }

    def calculate_transformative_score(self) -> float:
        """Calculate the transformative potential score."""
        return (
            self.worldview_challenge * 0.4 +
            self.critical_thinking * 0.4 +
            self.transformative_potential * 0.2
        )

    def get_average_user_rating(self) -> Optional[float]:
        """Get average user rating."""
        if not self.user_ratings:
            return None
        return sum(self.user_ratings) / len(self.user_ratings)
