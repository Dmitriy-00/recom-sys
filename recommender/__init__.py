"""
Рекомендательная система
"""
from .models import User, Item, Rating
from .content_based import ContentBasedRecommender
from .collaborative import CollaborativeRecommender
from .hybrid import HybridRecommender

__all__ = [
    'User',
    'Item',
    'Rating',
    'ContentBasedRecommender',
    'CollaborativeRecommender',
    'HybridRecommender'
]

__version__ = '1.0.0'
