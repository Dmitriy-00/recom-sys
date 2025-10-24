"""Data models for the recommendation system."""

from .material import Material, MaterialType, StructuralParams
from .user_profile import UserProfile, CognitiveStyle, UserPreferences
from .program import Program, ProgramStep

__all__ = [
    "Material",
    "MaterialType",
    "StructuralParams",
    "UserProfile",
    "CognitiveStyle",
    "UserPreferences",
    "Program",
    "ProgramStep",
]
