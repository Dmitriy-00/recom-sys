"""Users API routes."""

from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ...models import UserProfile, CognitiveStyle
from ...utils.storage import InMemoryStorage

router = APIRouter()
storage = InMemoryStorage()


class UserCreate(BaseModel):
    """Request model for creating a user."""
    username: str
    email: str
    cognitive_style: CognitiveStyle


class RateMaterialRequest(BaseModel):
    """Request for rating a material."""
    material_id: str
    rating: float
    transformation_delta: float = 5.0


@router.get("/", response_model=List[UserProfile])
async def get_users():
    """Get all users."""
    return storage.get_all_users()


@router.get("/{user_id}", response_model=UserProfile)
async def get_user(user_id: str):
    """Get a specific user by ID."""
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/", response_model=UserProfile, status_code=201)
async def create_user(user_create: UserCreate):
    """Create a new user profile."""
    # Create user with default preferences for their cognitive style
    user = UserProfile(
        username=user_create.username,
        email=user_create.email,
        cognitive_style=user_create.cognitive_style,
        structural_preferences=UserProfile.get_default_preferences_for_style(
            user_create.cognitive_style
        )
    )

    try:
        created = storage.add_user(user)
        return created
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{user_id}", response_model=UserProfile)
async def update_user(user_id: str, user: UserProfile):
    """Update a user profile."""
    if not storage.get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")

    user.id = user_id
    updated = storage.update_user(user)
    return updated


@router.post("/{user_id}/rate", response_model=UserProfile)
async def rate_material(user_id: str, request: RateMaterialRequest):
    """Rate a completed material and update user profile."""
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.update_from_completion(
        request.material_id,
        request.rating,
        request.transformation_delta
    )

    updated = storage.update_user(user)
    return updated


@router.post("/{user_id}/skip/{material_id}", response_model=UserProfile)
async def skip_material(user_id: str, material_id: str):
    """Mark a material as skipped."""
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.skip_material(material_id)
    updated = storage.update_user(user)
    return updated


@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: str):
    """Delete a user."""
    if not storage.get_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")

    storage.delete_user(user_id)
    return None
