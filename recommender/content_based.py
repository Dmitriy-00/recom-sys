"""
Content-Based рекомендательная система
Рекомендует товары на основе их характеристик и предпочтений пользователя
"""
import numpy as np
from typing import List, Dict, Tuple, Any
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import User, Item, Rating


class ContentBasedRecommender:
    """
    Content-Based рекомендатель

    Использует характеристики товаров для поиска похожих товаров.
    Рекомендует товары, похожие на те, которые понравились пользователю.
    """

    def __init__(self):
        self.users: Dict[int, User] = {}
        self.items: Dict[int, Item] = {}
        self.ratings: List[Rating] = []
        self.vectorizer = DictVectorizer(sparse=False)
        self.item_features_matrix = None
        self.is_fitted = False

    def add_user(self, user_id: int, preferences: Dict[str, Any] = None,
                 metadata: Dict[str, Any] = None) -> User:
        """Добавить пользователя"""
        user = User(
            user_id=user_id,
            preferences=preferences or {},
            metadata=metadata or {}
        )
        self.users[user_id] = user
        return user

    def add_item(self, item_id: int, features: Dict[str, Any] = None,
                 metadata: Dict[str, Any] = None) -> Item:
        """Добавить товар"""
        item = Item(
            item_id=item_id,
            features=features or {},
            metadata=metadata or {}
        )
        self.items[item_id] = item
        self.is_fitted = False  # Нужно переобучить
        return item

    def add_rating(self, user_id: int, item_id: int, rating: float,
                   timestamp: float = None) -> Rating:
        """Добавить рейтинг"""
        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        rating_obj = Rating(
            user_id=user_id,
            item_id=item_id,
            rating=rating,
            timestamp=timestamp
        )
        self.ratings.append(rating_obj)
        return rating_obj

    def fit(self):
        """Обучить модель (построить матрицу признаков)"""
        if not self.items:
            raise ValueError("No items to fit on")

        # Создаем список признаков для каждого товара
        item_features_list = []
        item_ids = []

        for item_id, item in sorted(self.items.items()):
            item_features_list.append(item.features)
            item_ids.append(item_id)

        # Векторизуем признаки
        self.item_features_matrix = self.vectorizer.fit_transform(item_features_list)
        self.item_ids = item_ids
        self.is_fitted = True

    def get_similar_items(self, item_id: int, top_n: int = 10) -> List[Tuple[int, float]]:
        """
        Получить похожие товары

        Args:
            item_id: ID товара
            top_n: Количество рекомендаций

        Returns:
            Список кортежей (item_id, similarity_score)
        """
        if not self.is_fitted:
            self.fit()

        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        # Находим индекс товара
        item_idx = self.item_ids.index(item_id)

        # Вычисляем косинусное сходство
        item_vector = self.item_features_matrix[item_idx].reshape(1, -1)
        similarities = cosine_similarity(item_vector, self.item_features_matrix)[0]

        # Сортируем по убыванию сходства
        similar_indices = np.argsort(similarities)[::-1]

        # Исключаем сам товар и берем top_n
        results = []
        for idx in similar_indices:
            if idx != item_idx:
                similar_item_id = self.item_ids[idx]
                similarity_score = similarities[idx]
                results.append((similar_item_id, similarity_score))

                if len(results) >= top_n:
                    break

        return results

    def recommend(self, user_id: int, top_n: int = 10,
                  min_rating: float = 4.0) -> List[Tuple[int, float]]:
        """
        Получить рекомендации для пользователя

        Args:
            user_id: ID пользователя
            top_n: Количество рекомендаций
            min_rating: Минимальный рейтинг для учета товаров

        Returns:
            Список кортежей (item_id, score)
        """
        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")

        if not self.is_fitted:
            self.fit()

        # Получаем товары, которые пользователь оценил высоко
        user_ratings = [r for r in self.ratings
                       if r.user_id == user_id and r.rating >= min_rating]

        if not user_ratings:
            # Если нет рейтингов, используем предпочтения пользователя
            return self._recommend_by_preferences(user_id, top_n)

        # Получаем товары, которые пользователь уже оценил
        rated_items = {r.item_id for r in self.ratings if r.user_id == user_id}

        # Для каждого высоко оцененного товара находим похожие
        item_scores: Dict[int, float] = {}

        for rating in user_ratings:
            similar_items = self.get_similar_items(rating.item_id, top_n * 2)

            for item_id, similarity in similar_items:
                if item_id not in rated_items:
                    # Взвешиваем сходство на рейтинг пользователя
                    score = similarity * rating.rating
                    item_scores[item_id] = item_scores.get(item_id, 0) + score

        # Сортируем и возвращаем top_n
        recommendations = sorted(item_scores.items(),
                               key=lambda x: x[1], reverse=True)[:top_n]

        return recommendations

    def _recommend_by_preferences(self, user_id: int, top_n: int) -> List[Tuple[int, float]]:
        """Рекомендации на основе предпочтений пользователя"""
        user = self.users[user_id]

        if not user.preferences:
            # Возвращаем случайные товары
            random_items = list(self.items.keys())[:top_n]
            return [(item_id, 0.0) for item_id in random_items]

        # Векторизуем предпочтения пользователя
        user_vector = self.vectorizer.transform([user.preferences])

        # Вычисляем сходство с каждым товаром
        similarities = cosine_similarity(user_vector, self.item_features_matrix)[0]

        # Сортируем и возвращаем top_n
        top_indices = np.argsort(similarities)[::-1][:top_n]
        recommendations = [(self.item_ids[idx], similarities[idx])
                         for idx in top_indices]

        return recommendations

    def get_user_profile(self, user_id: int) -> Dict[str, Any]:
        """Получить профиль пользователя на основе его рейтингов"""
        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")

        user_ratings = [r for r in self.ratings if r.user_id == user_id]

        if not user_ratings:
            return self.users[user_id].preferences.copy()

        # Агрегируем признаки товаров, взвешенные на рейтинги
        profile: Dict[str, float] = {}
        total_weight = 0

        for rating in user_ratings:
            item = self.items[rating.item_id]
            weight = rating.rating
            total_weight += weight

            for feature, value in item.features.items():
                if isinstance(value, (int, float)):
                    profile[feature] = profile.get(feature, 0) + value * weight
                elif isinstance(value, str):
                    # Для категориальных признаков просто накапливаем вес
                    key = f"{feature}_{value}"
                    profile[key] = profile.get(key, 0) + weight

        # Нормализуем
        if total_weight > 0:
            profile = {k: v / total_weight for k, v in profile.items()}

        return profile
