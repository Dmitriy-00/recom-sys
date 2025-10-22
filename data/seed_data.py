"""Seed data with example materials."""

from recommender.models import (
    Material, MaterialType, StructuralParams,
    UserProfile, CognitiveStyle, UserPreferences
)
from recommender.utils import InMemoryStorage


def load_example_materials():
    """Load example materials into storage."""
    storage = InMemoryStorage()

    materials = [
        # Movies
        Material(
            id="arrival_2016",
            title="Arrival",
            material_type=MaterialType.MOVIE,
            description="A linguist works with the military to communicate with alien lifeforms after twelve mysterious spacecraft appear around the world. As she learns their language, she begins to perceive time differently.",
            concepts=["linguistic-relativity", "determinism", "time-perception", "communication"],
            topics=["language", "aliens", "free-will", "destiny"],
            perspective="deterministic-optimism",
            structural_params=StructuralParams(
                asl=6.5,
                color_palette="cold",
                emotional_trajectory="contemplative-cathartic",
                composition="symmetric",
                intensity=7.0
            ),
            worldview_challenge=8.5,
            critical_thinking=9.0,
            transformative_potential=8.7,
            author_director="Denis Villeneuve",
            year=2016,
            duration_minutes=116,
            language="en",
            expert_rating=9.2,
            emotional_load=7.5,
            triggers=["grief", "loss-of-child"]
        ),
        Material(
            id="primer_2004",
            title="Primer",
            material_type=MaterialType.MOVIE,
            description="Four friends accidentally discover the means to cause brief time travel. As they experiment with it, their relationship deteriorates and the ethical implications become overwhelming.",
            concepts=["causality", "ethics", "complexity", "unintended-consequences"],
            topics=["time-travel", "technology", "friendship", "morality"],
            perspective="scientific-pessimism",
            structural_params=StructuralParams(
                asl=4.2,
                color_palette="neutral",
                emotional_trajectory="slow-burn-dread",
                composition="documentary-style",
                intensity=8.5
            ),
            worldview_challenge=9.0,
            critical_thinking=9.5,
            transformative_potential=8.8,
            author_director="Shane Carruth",
            year=2004,
            duration_minutes=77,
            language="en",
            expert_rating=8.5,
            emotional_load=8.0,
            triggers=[]
        ),
        Material(
            id="before_sunrise_1995",
            title="Before Sunrise",
            material_type=MaterialType.MOVIE,
            description="A young American man and a French woman meet on a train and spend one evening together in Vienna, engaging in deep conversations about life, love, and existence.",
            concepts=["connection", "existentialism", "authenticity", "temporality"],
            topics=["relationships", "philosophy", "youth", "meaning"],
            perspective="existential-romantic",
            structural_params=StructuralParams(
                asl=8.5,
                color_palette="warm",
                emotional_trajectory="gentle-upward",
                composition="naturalistic",
                intensity=5.0
            ),
            worldview_challenge=6.5,
            critical_thinking=7.0,
            transformative_potential=7.2,
            author_director="Richard Linklater",
            year=1995,
            duration_minutes=101,
            language="en",
            expert_rating=8.8,
            emotional_load=4.5,
            triggers=[]
        ),

        # Books
        Material(
            id="sapiens_harari",
            title="Sapiens: A Brief History of Humankind",
            material_type=MaterialType.BOOK,
            description="A sweeping history of humanity from the Stone Age to the modern age, exploring how biology and history have defined us and enhanced our understanding of what it means to be human.",
            concepts=["evolution", "collective-myths", "agriculture-revolution", "cognitive-revolution"],
            topics=["history", "anthropology", "society", "progress"],
            perspective="materialist-humanist",
            structural_params=StructuralParams(
                tempo=6.0,
                metaphor_density=5.5,
                complexity=7.0,
                narration_type="3rd-person-omniscient",
                intensity=6.0
            ),
            worldview_challenge=8.0,
            critical_thinking=8.5,
            transformative_potential=8.2,
            author_director="Yuval Noah Harari",
            year=2011,
            duration_minutes=900,  # ~15 hours reading time
            language="en",
            expert_rating=8.7,
            emotional_load=5.5,
            triggers=[]
        ),
        Material(
            id="godel_escher_bach",
            title="Gödel, Escher, Bach: An Eternal Golden Braid",
            material_type=MaterialType.BOOK,
            description="A Pulitzer Prize-winning book exploring how systems can acquire meaning by looking at the works of logician Kurt Gödel, artist M.C. Escher, and composer Johann Sebastian Bach.",
            concepts=["self-reference", "consciousness", "formal-systems", "emergence"],
            topics=["mathematics", "music", "art", "cognition"],
            perspective="computational-mysticism",
            structural_params=StructuralParams(
                tempo=3.5,
                metaphor_density=9.0,
                complexity=9.5,
                narration_type="dialogues-and-essays",
                intensity=7.5
            ),
            worldview_challenge=9.5,
            critical_thinking=10.0,
            transformative_potential=9.2,
            author_director="Douglas Hofstadter",
            year=1979,
            duration_minutes=1800,  # ~30 hours reading time
            language="en",
            expert_rating=9.5,
            emotional_load=7.0,
            triggers=[]
        ),
        Material(
            id="the_alchemist",
            title="The Alchemist",
            material_type=MaterialType.BOOK,
            description="A young shepherd named Santiago travels from his homeland in Spain to the Egyptian desert in search of a treasure buried near the Pyramids, learning profound lessons about following one's dreams.",
            concepts=["personal-legend", "universal-language", "manifestation", "journey"],
            topics=["dreams", "spirituality", "self-discovery", "destiny"],
            perspective="mystical-optimism",
            structural_params=StructuralParams(
                tempo=7.5,
                metaphor_density=8.5,
                complexity=4.5,
                narration_type="3rd-person-limited",
                intensity=5.5
            ),
            worldview_challenge=5.5,
            critical_thinking=5.0,
            transformative_potential=6.8,
            author_director="Paulo Coelho",
            year=1988,
            duration_minutes=240,  # ~4 hours reading time
            language="en",
            expert_rating=7.2,
            emotional_load=4.0,
            triggers=[]
        ),

        # Games
        Material(
            id="the_stanley_parable",
            title="The Stanley Parable",
            material_type=MaterialType.GAME,
            description="An experimental game about choice, freedom, storytelling, and reality. The player controls Stanley, an office worker, as a narrator tries to guide them through a story that constantly changes based on player choices.",
            concepts=["free-will", "narrative", "meta-fiction", "choice-illusion"],
            topics=["agency", "game-design", "philosophy", "absurdism"],
            perspective="postmodern-satirical",
            structural_params=StructuralParams(
                player_agency=9.5,
                branching=18,
                moral_ambiguity=6.0,
                intensity=6.5
            ),
            worldview_challenge=8.5,
            critical_thinking=8.8,
            transformative_potential=8.3,
            author_director="Davey Wreden",
            year=2013,
            duration_minutes=180,  # ~3 hours
            language="en",
            expert_rating=9.0,
            emotional_load=5.0,
            triggers=[]
        ),
        Material(
            id="papers_please",
            title="Papers, Please",
            material_type=MaterialType.GAME,
            description="A dystopian game where the player takes on the role of an immigration officer in a fictional totalitarian state. Every decision affects the player's family and others, creating moral dilemmas.",
            concepts=["bureaucracy", "moral-compromise", "authoritarianism", "survival-ethics"],
            topics=["immigration", "totalitarianism", "family", "justice"],
            perspective="moral-realism",
            structural_params=StructuralParams(
                player_agency=7.5,
                branching=12,
                moral_ambiguity=9.5,
                intensity=8.5
            ),
            worldview_challenge=8.8,
            critical_thinking=9.2,
            transformative_potential=8.9,
            author_director="Lucas Pope",
            year=2013,
            duration_minutes=300,  # ~5 hours
            language="en",
            expert_rating=9.3,
            emotional_load=8.5,
            triggers=["authoritarianism", "moral-distress", "family-danger"]
        ),
        Material(
            id="disco_elysium",
            title="Disco Elysium",
            material_type=MaterialType.GAME,
            description="A groundbreaking RPG about a detective with amnesia in a city still recovering from a revolution. The game explores political ideologies, personal identity, and the nature of consciousness through deep dialogue and choices.",
            concepts=["identity", "ideology", "consciousness", "political-philosophy"],
            topics=["detective-work", "politics", "addiction", "self-discovery"],
            perspective="philosophical-pluralism",
            structural_params=StructuralParams(
                player_agency=8.5,
                branching=25,
                moral_ambiguity=9.0,
                intensity=8.0
            ),
            worldview_challenge=9.5,
            critical_thinking=9.8,
            transformative_potential=9.3,
            author_director="Robert Kurvitz",
            year=2019,
            duration_minutes=1200,  # ~20 hours
            language="en",
            expert_rating=9.7,
            emotional_load=7.5,
            triggers=["addiction", "violence", "political-extremism"]
        ),
    ]

    for material in materials:
        storage.add_material(material)

    return materials


def load_example_users():
    """Load example user profiles."""
    storage = InMemoryStorage()

    users = [
        UserProfile(
            id="user_analytical_1",
            username="alice_thinker",
            email="alice@example.com",
            cognitive_style=CognitiveStyle.ANALYTICAL,
            structural_preferences=UserProfile.get_default_preferences_for_style(
                CognitiveStyle.ANALYTICAL
            ),
            favorite_concepts=["determinism", "consciousness", "complexity"],
            favorite_topics=["philosophy", "science", "mathematics"],
            worldview="scientific-rationalism",
            learning_goals=["improve-critical-thinking", "understand-consciousness"],
            target_transformation_areas=["philosophical-thinking", "systems-thinking"],
            current_emotional_capacity=8.0,
            transformation_score=35.0,
            critical_thinking_score=60.0
        ),
        UserProfile(
            id="user_visual_1",
            username="bob_visual",
            email="bob@example.com",
            cognitive_style=CognitiveStyle.VISUAL,
            structural_preferences=UserProfile.get_default_preferences_for_style(
                CognitiveStyle.VISUAL
            ),
            favorite_concepts=["aesthetics", "perception", "composition"],
            favorite_topics=["art", "cinema", "design"],
            worldview="aesthetic-experientialist",
            learning_goals=["develop-visual-literacy", "understand-art-theory"],
            target_transformation_areas=["visual-thinking", "creative-perception"],
            current_emotional_capacity=7.5,
            transformation_score=25.0,
            critical_thinking_score=45.0
        ),
        UserProfile(
            id="user_empathetic_1",
            username="carol_empathy",
            email="carol@example.com",
            cognitive_style=CognitiveStyle.EMPATHETIC,
            structural_preferences=UserProfile.get_default_preferences_for_style(
                CognitiveStyle.EMPATHETIC
            ),
            favorite_concepts=["connection", "relationships", "meaning"],
            favorite_topics=["psychology", "relationships", "spirituality"],
            worldview="humanistic-existentialism",
            learning_goals=["develop-empathy", "understand-human-nature"],
            target_transformation_areas=["emotional-intelligence", "interpersonal-wisdom"],
            avoided_triggers=["violence", "abuse"],
            current_emotional_capacity=6.5,
            transformation_score=40.0,
            critical_thinking_score=55.0
        ),
    ]

    for user in users:
        storage.add_user(user)

    return users


def seed_all_data():
    """Seed all example data."""
    materials = load_example_materials()
    users = load_example_users()

    print(f"Loaded {len(materials)} materials")
    print(f"Loaded {len(users)} users")

    return materials, users


if __name__ == "__main__":
    seed_all_data()
    print("Example data loaded successfully!")
