"""Tests for scoring modules."""

import pytest
from recommender.models import (
    Material, MaterialType, StructuralParams,
    UserProfile, CognitiveStyle, UserPreferences
)
from recommender.core.scoring import ContentScorer, StructuralScorer, TransformativeScorer


def test_content_scorer_perfect_match():
    """Test content scorer with perfect concept match."""
    material = Material(
        title="Test Material",
        material_type=MaterialType.MOVIE,
        description="A test material",
        concepts=["determinism", "free-will"],
        topics=["philosophy", "science"],
        perspective="scientific-rationalism",
        structural_params=StructuralParams(asl=5.0),
        worldview_challenge=8.0,
        critical_thinking=8.0,
        transformative_potential=8.0,
        emotional_load=5.0
    )

    user = UserProfile(
        username="test_user",
        cognitive_style=CognitiveStyle.ANALYTICAL,
        favorite_concepts=["determinism", "free-will"],
        favorite_topics=["philosophy", "science"],
        worldview="scientific-rationalism"
    )

    scorer = ContentScorer()
    score = scorer.calculate_score(material, user)

    assert score > 0.7, f"Expected high content score for perfect match, got {score}"


def test_structural_scorer_analytical():
    """Test structural scorer with analytical cognitive style."""
    material = Material(
        title="Complex Book",
        material_type=MaterialType.BOOK,
        description="A complex book",
        concepts=["test"],
        topics=["test"],
        perspective="test",
        structural_params=StructuralParams(
            complexity=8.0,
            tempo=5.0
        ),
        worldview_challenge=8.0,
        critical_thinking=8.0,
        transformative_potential=8.0,
        emotional_load=5.0
    )

    user = UserProfile(
        username="analytical_user",
        cognitive_style=CognitiveStyle.ANALYTICAL
    )

    scorer = StructuralScorer()
    score = scorer.calculate_score(material, user)

    assert 0.0 <= score <= 1.0, f"Score should be between 0 and 1, got {score}"
    assert score > 0.5, f"Analytical user should like high complexity, got {score}"


def test_transformative_scorer():
    """Test transformative scorer."""
    material = Material(
        title="Transformative Material",
        material_type=MaterialType.MOVIE,
        description="A transformative material",
        concepts=["consciousness"],
        topics=["philosophy"],
        perspective="test",
        structural_params=StructuralParams(asl=5.0),
        worldview_challenge=8.0,
        critical_thinking=9.0,
        transformative_potential=8.5,
        emotional_load=6.0
    )

    user = UserProfile(
        username="learner",
        cognitive_style=CognitiveStyle.ANALYTICAL,
        target_transformation_areas=["consciousness", "philosophy"],
        transformation_score=50.0,
        current_emotional_capacity=8.0
    )

    scorer = TransformativeScorer()
    score = scorer.calculate_score(material, user)

    assert 0.0 <= score <= 1.0, f"Score should be between 0 and 1, got {score}"
    assert score > 0.5, f"Should have good transformative score with aligned goals, got {score}"


def test_trigger_check():
    """Test trigger checking."""
    material = Material(
        title="Heavy Material",
        material_type=MaterialType.MOVIE,
        description="Contains triggers",
        concepts=["test"],
        topics=["test"],
        perspective="test",
        structural_params=StructuralParams(asl=5.0),
        worldview_challenge=8.0,
        critical_thinking=8.0,
        transformative_potential=8.0,
        emotional_load=5.0,
        triggers=["violence", "abuse"]
    )

    user = UserProfile(
        username="sensitive_user",
        cognitive_style=CognitiveStyle.EMPATHETIC,
        avoided_triggers=["violence"]
    )

    scorer = TransformativeScorer()
    has_triggers = scorer.check_triggers(material, user)

    assert not has_triggers, "Should detect trigger match"


def test_emotional_capacity_check():
    """Test emotional capacity checking."""
    material = Material(
        title="Heavy Material",
        material_type=MaterialType.MOVIE,
        description="Emotionally heavy",
        concepts=["test"],
        topics=["test"],
        perspective="test",
        structural_params=StructuralParams(asl=5.0),
        worldview_challenge=8.0,
        critical_thinking=8.0,
        transformative_potential=8.0,
        emotional_load=9.0
    )

    user = UserProfile(
        username="low_capacity_user",
        cognitive_style=CognitiveStyle.EMPATHETIC,
        current_emotional_capacity=5.0
    )

    scorer = TransformativeScorer()
    has_capacity = scorer.check_emotional_capacity(material, user)

    assert not has_capacity, "Should detect insufficient emotional capacity"
