"""Tests for recommendation engine."""

import pytest
from recommender.models import (
    Material, MaterialType, StructuralParams,
    UserProfile, CognitiveStyle
)
from recommender.core import RecommendationEngine


@pytest.fixture
def sample_materials():
    """Create sample materials for testing."""
    return [
        Material(
            id="mat1",
            title="Analytical Movie",
            material_type=MaterialType.MOVIE,
            description="For analytical minds",
            concepts=["determinism", "complexity"],
            topics=["science", "philosophy"],
            perspective="scientific",
            structural_params=StructuralParams(asl=6.0, complexity=8.0),
            worldview_challenge=8.0,
            critical_thinking=9.0,
            transformative_potential=8.5,
            emotional_load=6.0
        ),
        Material(
            id="mat2",
            title="Visual Book",
            material_type=MaterialType.BOOK,
            description="For visual learners",
            concepts=["aesthetics", "perception"],
            topics=["art", "design"],
            perspective="aesthetic",
            structural_params=StructuralParams(complexity=5.0, metaphor_density=7.0),
            worldview_challenge=6.0,
            critical_thinking=6.5,
            transformative_potential=6.8,
            emotional_load=4.0
        ),
        Material(
            id="mat3",
            title="Empathetic Story",
            material_type=MaterialType.BOOK,
            description="Emotional depth",
            concepts=["connection", "relationships"],
            topics=["psychology", "humanity"],
            perspective="humanistic",
            structural_params=StructuralParams(complexity=6.0, intensity=8.0),
            worldview_challenge=7.0,
            critical_thinking=7.0,
            transformative_potential=7.5,
            emotional_load=8.5,
            triggers=["loss"]
        ),
    ]


@pytest.fixture
def analytical_user():
    """Create an analytical user profile."""
    return UserProfile(
        id="user1",
        username="analytical_alice",
        cognitive_style=CognitiveStyle.ANALYTICAL,
        favorite_concepts=["determinism", "complexity", "systems"],
        favorite_topics=["science", "philosophy", "mathematics"],
        worldview="scientific-rationalism",
        current_emotional_capacity=8.0,
        transformation_score=40.0
    )


def test_recommendation_engine_initialization():
    """Test engine initialization with default weights."""
    engine = RecommendationEngine()

    assert engine.content_weight == 0.4
    assert engine.structural_weight == 0.4
    assert engine.transformative_weight == 0.2


def test_score_material(sample_materials, analytical_user):
    """Test scoring a single material."""
    engine = RecommendationEngine()
    material = sample_materials[0]  # Analytical movie

    result = engine.score_material(material, analytical_user)

    assert result is not None
    score, breakdown = result

    assert 0.0 <= score <= 1.0
    assert "content_fit" in breakdown
    assert "structural_fit" in breakdown
    assert "transformative_potential" in breakdown
    assert "overall" in breakdown
    assert breakdown["overall"] == score


def test_recommend_materials(sample_materials, analytical_user):
    """Test getting top recommendations."""
    engine = RecommendationEngine()

    recommendations = engine.recommend_materials(
        materials=sample_materials,
        user=analytical_user,
        top_k=2
    )

    assert len(recommendations) <= 2
    assert len(recommendations) > 0

    # Check that recommendations are sorted by score
    if len(recommendations) > 1:
        assert recommendations[0][1] >= recommendations[1][1]


def test_filter_triggers(sample_materials, analytical_user):
    """Test that materials with triggers are filtered out."""
    # Add a trigger to user
    analytical_user.avoided_triggers = ["loss"]

    engine = RecommendationEngine()
    recommendations = engine.recommend_materials(
        materials=sample_materials,
        user=analytical_user,
        top_k=10,
        exclude_triggers=True
    )

    # Material with "loss" trigger should be excluded
    material_ids = [m.id for m, _, _ in recommendations]
    assert "mat3" not in material_ids


def test_filter_completed_materials(sample_materials, analytical_user):
    """Test that completed materials are not recommended."""
    analytical_user.completed_materials = ["mat1"]

    engine = RecommendationEngine()
    recommendations = engine.recommend_materials(
        materials=sample_materials,
        user=analytical_user,
        top_k=10
    )

    # Completed material should be excluded
    material_ids = [m.id for m, _, _ in recommendations]
    assert "mat1" not in material_ids


def test_find_similar_materials(sample_materials):
    """Test finding similar materials."""
    engine = RecommendationEngine()
    target = sample_materials[0]

    similar = engine.find_similar_materials(
        target_material=target,
        candidate_materials=sample_materials,
        top_k=2
    )

    # Should not include the target itself
    assert all(m.id != target.id for m, _ in similar)
    assert len(similar) <= 2
