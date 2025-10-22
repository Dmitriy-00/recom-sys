"""
Модели данных для рекомендательной системы
"""
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class User:
    """Модель пользователя"""
    user_id: int
    preferences: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __hash__(self):
        return hash(self.user_id)

    def __eq__(self, other):
        if isinstance(other, User):
            return self.user_id == other.user_id
        return False


@dataclass
class Item:
    """Модель товара/контента"""
    item_id: int
    features: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __hash__(self):
        return hash(self.item_id)

    def __eq__(self, other):
        if isinstance(other, Item):
            return self.item_id == other.item_id
        return False


@dataclass
class Rating:
    """Модель рейтинга/взаимодействия"""
    user_id: int
    item_id: int
    rating: float
    timestamp: Optional[float] = None

    def __post_init__(self):
        if self.rating < 0:
            raise ValueError("Rating cannot be negative")
