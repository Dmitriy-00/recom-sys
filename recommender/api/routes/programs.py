"""Programs API routes."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ...models import Program
from ...core import RecommendationEngine, ProgramOptimizer
from ...utils.storage import InMemoryStorage

router = APIRouter()
storage = InMemoryStorage()


class CreateProgramRequest(BaseModel):
    """Request to create a new program."""
    user_id: str
    target_concepts: List[str]
    program_length: int = 5
    title: Optional[str] = None
    description: Optional[str] = None


class CompleteStepRequest(BaseModel):
    """Request to complete a program step."""
    step_number: int
    rating: float


@router.post("/", response_model=Program, status_code=201)
async def create_program(request: CreateProgramRequest):
    """
    Create a personalized learning program for a user.

    - **user_id**: User ID
    - **target_concepts**: List of concepts to cover
    - **program_length**: Number of materials in the program (default: 5)
    - **title**: Optional custom title
    - **description**: Optional custom description
    """
    user = storage.get_user(request.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    materials = storage.get_all_materials()
    if not materials:
        raise HTTPException(status_code=400, detail="No materials available")

    engine = RecommendationEngine()
    optimizer = ProgramOptimizer(engine)

    try:
        program = optimizer.create_program(
            user=user,
            materials=materials,
            target_concepts=request.target_concepts,
            program_length=request.program_length,
            title=request.title,
            description=request.description
        )

        created = storage.add_program(program)
        return created

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/user/{user_id}", response_model=List[Program])
async def get_user_programs(
    user_id: str,
    active_only: bool = Query(True, description="Only return active programs")
):
    """Get all programs for a user."""
    user = storage.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    programs = storage.get_programs_by_user(user_id)

    if active_only:
        programs = [p for p in programs if p.is_active]

    return programs


@router.get("/{program_id}", response_model=Program)
async def get_program(program_id: str):
    """Get a specific program by ID."""
    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    return program


@router.post("/{program_id}/complete-step", response_model=Program)
async def complete_step(program_id: str, request: CompleteStepRequest):
    """
    Mark a program step as completed.

    - **program_id**: Program ID
    - **step_number**: Step number to complete
    - **rating**: User rating for the material (1-10)
    """
    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    user = storage.get_user(program.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Find the step
    step = next((s for s in program.steps if s.step_number == request.step_number), None)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")

    if step.completed:
        raise HTTPException(status_code=400, detail="Step already completed")

    # Complete the step
    program.complete_step(request.step_number, request.rating)

    # Update user profile
    user.update_from_completion(
        material_id=step.material_id,
        rating=request.rating,
        transformation_delta=5.0  # Could be calculated based on material
    )

    # Adapt program if needed
    engine = RecommendationEngine()
    optimizer = ProgramOptimizer(engine)
    program = optimizer.adapt_program(program, user, step)

    # Save updates
    storage.update_program(program)
    storage.update_user(user)

    return program


@router.post("/{program_id}/start", response_model=Program)
async def start_program(program_id: str):
    """Mark a program as started."""
    from datetime import datetime

    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    if program.started_at:
        raise HTTPException(status_code=400, detail="Program already started")

    program.started_at = datetime.utcnow()
    updated = storage.update_program(program)
    return updated


@router.post("/{program_id}/pause", response_model=Program)
async def pause_program(program_id: str):
    """Pause a program."""
    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    program.is_active = False
    updated = storage.update_program(program)
    return updated


@router.post("/{program_id}/resume", response_model=Program)
async def resume_program(program_id: str):
    """Resume a paused program."""
    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    program.is_active = True
    updated = storage.update_program(program)
    return updated


@router.delete("/{program_id}", status_code=204)
async def delete_program(program_id: str):
    """Delete a program."""
    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    storage.delete_program(program_id)
    return None


@router.get("/{program_id}/next-step")
async def get_next_step(program_id: str):
    """Get the next incomplete step in a program."""
    program = storage.get_program(program_id)
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    next_step = program.get_next_step()
    if not next_step:
        raise HTTPException(status_code=404, detail="No incomplete steps found")

    return next_step
