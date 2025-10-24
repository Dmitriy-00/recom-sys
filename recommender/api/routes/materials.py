"""Materials API routes."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ...models import Material, MaterialType
from ...utils.storage import InMemoryStorage

router = APIRouter()

# In-memory storage (will be replaced with database)
storage = InMemoryStorage()


class MaterialCreate(BaseModel):
    """Request model for creating a material."""
    pass  # Material model already has all fields


@router.get("/", response_model=List[Material])
async def get_materials(
    material_type: Optional[MaterialType] = None,
    concept: Optional[str] = None,
    min_rating: Optional[float] = Query(None, ge=1, le=10),
    limit: int = Query(50, ge=1, le=100)
):
    """
    Get all materials with optional filters.

    - **material_type**: Filter by type (movie/book/game)
    - **concept**: Filter by concept
    - **min_rating**: Minimum expert rating
    - **limit**: Maximum number of results
    """
    materials = storage.get_all_materials()

    # Apply filters
    if material_type:
        materials = [m for m in materials if m.material_type == material_type]

    if concept:
        concept_lower = concept.lower()
        materials = [
            m for m in materials
            if any(concept_lower in c.lower() for c in m.concepts)
        ]

    if min_rating is not None:
        materials = [
            m for m in materials
            if m.expert_rating and m.expert_rating >= min_rating
        ]

    return materials[:limit]


@router.get("/{material_id}", response_model=Material)
async def get_material(material_id: str):
    """Get a specific material by ID."""
    material = storage.get_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return material


@router.post("/", response_model=Material, status_code=201)
async def create_material(material: Material):
    """Create a new material."""
    try:
        created = storage.add_material(material)
        return created
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{material_id}", response_model=Material)
async def update_material(material_id: str, material: Material):
    """Update an existing material."""
    if not storage.get_material(material_id):
        raise HTTPException(status_code=404, detail="Material not found")

    material.id = material_id
    updated = storage.update_material(material)
    return updated


@router.delete("/{material_id}", status_code=204)
async def delete_material(material_id: str):
    """Delete a material."""
    if not storage.get_material(material_id):
        raise HTTPException(status_code=404, detail="Material not found")

    storage.delete_material(material_id)
    return None


@router.get("/{material_id}/similar", response_model=List[Material])
async def get_similar_materials(
    material_id: str,
    limit: int = Query(5, ge=1, le=20)
):
    """Get materials similar to the specified material."""
    from ...core import RecommendationEngine

    material = storage.get_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")

    all_materials = storage.get_all_materials()
    engine = RecommendationEngine()

    similar = engine.find_similar_materials(material, all_materials, top_k=limit)

    return [m for m, score in similar]
