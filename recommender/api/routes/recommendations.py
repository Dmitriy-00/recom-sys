"""Recommendations API routes."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ...models import Material
from ...core import RecommendationEngine
from ...utils.storage import InMemoryStorage

router = APIRouter()
storage = InMemoryStorage()


class RecommendationResponse(BaseModel):
    """Response model for recommendations."""
    material: Material
    overall_score: float
    content_fit: float
    structural_fit: float
    transformative_potential: float
    reasoning: str


class ScoreResponse(BaseModel):
    """Response for scoring a specific material."""
    material_id: str
    material_title: str
    overall_score: float
    content_fit: float
    structural_fit: float
    transformative_potential: float


@router.get("/{user_id}", response_model=List[RecommendationResponse])
async def get_recommendations(
    user_id: str,
    top_k: int = Query(10, ge=1, le=50),
    min_score: float = Query(0.4, ge=0, le=1),
    material_type: Optional[str] = None
):
    """
    Get personalized recommendations for a user.

    - **user_id**: User ID
    - **top_k**: Number of recommendations to return
    - **min_score**: Minimum score threshold (0-1)
    - **material_type**: Optional filter by material type
    """
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    materials = storage.get_all_materials()

    # Filter by material type if specified
    if material_type:
        try:
            from ...models import MaterialType
            mat_type = MaterialType(material_type)
            materials = [m for m in materials if m.material_type == mat_type]
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid material type: {material_type}")

    engine = RecommendationEngine()
    recommendations = engine.recommend_materials(
        materials=materials,
        user=user,
        top_k=top_k,
        min_score=min_score
    )

    # Format response
    response = []
    for material, score, breakdown in recommendations:
        response.append(RecommendationResponse(
            material=material,
            overall_score=breakdown["overall"],
            content_fit=breakdown["content_fit"],
            structural_fit=breakdown["structural_fit"],
            transformative_potential=breakdown["transformative_potential"],
            reasoning=_generate_recommendation_reasoning(material, user, breakdown)
        ))

    return response


@router.get("/{user_id}/next", response_model=RecommendationResponse)
async def get_next_recommendation(user_id: str):
    """
    Get the single best next recommendation for a user.

    Returns the highest scoring material that fits the user's profile.
    """
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    materials = storage.get_all_materials()
    engine = RecommendationEngine()

    result = engine.recommend_single(materials, user)

    if not result:
        raise HTTPException(status_code=404, detail="No suitable recommendations found")

    material, score, breakdown = result

    return RecommendationResponse(
        material=material,
        overall_score=breakdown["overall"],
        content_fit=breakdown["content_fit"],
        structural_fit=breakdown["structural_fit"],
        transformative_potential=breakdown["transformative_potential"],
        reasoning=_generate_recommendation_reasoning(material, user, breakdown)
    )


@router.post("/{user_id}/score/{material_id}", response_model=ScoreResponse)
async def score_material(user_id: str, material_id: str):
    """
    Score a specific material for a user.

    Useful for understanding why a material was or wasn't recommended.
    """
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    material = storage.get_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")

    engine = RecommendationEngine()
    result = engine.score_material(material, user, exclude_triggers=False)

    if not result:
        raise HTTPException(
            status_code=400,
            detail="Material contains user's triggers or exceeds emotional capacity"
        )

    score, breakdown = result

    return ScoreResponse(
        material_id=material_id,
        material_title=material.title,
        overall_score=breakdown["overall"],
        content_fit=breakdown["content_fit"],
        structural_fit=breakdown["structural_fit"],
        transformative_potential=breakdown["transformative_potential"]
    )


def _generate_recommendation_reasoning(material, user, breakdown) -> str:
    """Generate human-readable reasoning for a recommendation."""
    reasons = []

    # Content fit
    if breakdown["content_fit"] > 0.7:
        reasons.append("Strongly aligns with your interests")
    elif breakdown["content_fit"] > 0.5:
        reasons.append("Matches your interests")

    # Structural fit
    if breakdown["structural_fit"] > 0.7:
        reasons.append(f"Perfect fit for {user.cognitive_style.value} cognitive style")
    elif breakdown["structural_fit"] > 0.5:
        reasons.append("Good structural match")

    # Transformative potential
    if breakdown["transformative_potential"] > 0.7:
        reasons.append("High transformative potential")
    elif breakdown["transformative_potential"] > 0.5:
        reasons.append("Moderate transformative value")

    # Material-specific
    if material.expert_rating and material.expert_rating > 8:
        reasons.append("Highly rated by experts")

    if not reasons:
        reasons.append("Recommended based on your profile")

    return "; ".join(reasons)
