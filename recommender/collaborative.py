"""
Collaborative Filtering рекомендательная система
Рекомендует товары на основе поведения похожих пользователей
"""
import numpy as np
from typing import List, Dict, Tuple, Any
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import csr_matrix

from .models import User, Item, Rating


class CollaborativeRecommender:
    """
    Collaborative Filtering рекомендатель

    Использует user-item матрицу для поиска похожих пользователей
    и рекомендации товаров на основе их предпочтений.

    Поддерживает два режима:
    - user-based: находит похожих пользователей
    - item-based: находит похожие товары на основе совместных рейтингов
    """

    def __init__(self, mode: str = 'user-based'):
        """
        Args:
            mode: 'user-based' или 'item-based'
        """
        if mode not in ['user-based', 'item-based']:
            raise ValueError("mode must be 'user-based' or 'item-based'")

        self.mode = mode
        self.users: Dict[int, User] = {}
        self.items: Dict[int, Item] = {}
        self.ratings: List[Rating] = []
        self.user_item_matrix = None
        self.similarity_matrix = None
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
        self.is_fitted = False  # Нужно переобучить
        return rating_obj

    def fit(self):
        """Обучить модель (построить матрицу рейтингов и вычислить сходство)"""
        if not self.ratings:
            raise ValueError("No ratings to fit on")

        # Создаем отображения ID -> индекс
        self.user_ids = sorted(self.users.keys())
        self.item_ids = sorted(self.items.keys())

        self.user_id_to_idx = {uid: idx for idx, uid in enumerate(self.user_ids)}
        self.item_id_to_idx = {iid: idx for idx, iid in enumerate(self.item_ids)}

        # Создаем user-item матрицу
        n_users = len(self.user_ids)
        n_items = len(self.item_ids)

        self.user_item_matrix = np.zeros((n_users, n_items))

        for rating in self.ratings:
            user_idx = self.user_id_to_idx[rating.user_id]
            item_idx = self.item_id_to_idx[rating.item_id]
            self.user_item_matrix[user_idx, item_idx] = rating.rating

        # Вычисляем матрицу сходства
        if self.mode == 'user-based':
            # Сходство между пользователями
            self.similarity_matrix = cosine_similarity(self.user_item_matrix)
        else:  # item-based
            # Сходство между товарами
            self.similarity_matrix = cosine_similarity(self.user_item_matrix.T)

        self.is_fitted = True

    def get_similar_users(self, user_id: int, top_n: int = 10) -> List[Tuple[int, float]]:
        """
        Получить похожих пользователей

        Args:
            user_id: ID пользователя
            top_n: Количество похожих пользователей

        Returns:
            Список кортежей (user_id, similarity_score)
        """
        if not self.is_fitted:
            self.fit()

        if self.mode != 'user-based':
            raise ValueError("This method only works in user-based mode")

        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")

        user_idx = self.user_id_to_idx[user_id]
        similarities = self.similarity_matrix[user_idx]

        # Сортируем по убыванию сходства
        similar_indices = np.argsort(similarities)[::-1]

        # Исключаем самого пользователя и берем top_n
        results = []
        for idx in similar_indices:
            if idx != user_idx:
                similar_user_id = self.user_ids[idx]
                similarity_score = similarities[idx]
                results.append((similar_user_id, similarity_score))

                if len(results) >= top_n:
                    break

        return results

    def get_similar_items(self, item_id: int, top_n: int = 10) -> List[Tuple[int, float]]:
        """
        Получить похожие товары

        Args:
            item_id: ID товара
            top_n: Количество похожих товаров

        Returns:
            Список кортежей (item_id, similarity_score)
        """
        if not self.is_fitted:
            self.fit()

        if self.mode != 'item-based':
            raise ValueError("This method only works in item-based mode")

        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item_idx = self.item_id_to_idx[item_id]
        similarities = self.similarity_matrix[item_idx]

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

    def recommend(self, user_id: int, top_n: int = 10) -> List[Tuple[int, float]]:
        """
        Получить рекомендации для пользователя

        Args:
            user_id: ID пользователя
            top_n: Количество рекомендаций

        Returns:
            Список кортежей (item_id, predicted_rating)
        """
        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")

        if not self.is_fitted:
            self.fit()

        if self.mode == 'user-based':
            return self._recommend_user_based(user_id, top_n)
        else:
            return self._recommend_item_based(user_id, top_n)

    def _recommend_user_based(self, user_id: int, top_n: int) -> List[Tuple[int, float]]:
        """Рекомендации на основе похожих пользователей"""
        user_idx = self.user_id_to_idx[user_id]

        # Получаем товары, которые пользователь уже оценил
        rated_items_idx = np.where(self.user_item_matrix[user_idx] > 0)[0]
        rated_items = set(rated_items_idx)

        # Получаем сходство с другими пользователями
        user_similarities = self.similarity_matrix[user_idx]

        # Предсказываем рейтинги для неоцененных товаров
        predictions = {}

        for item_idx in range(len(self.item_ids)):
            if item_idx in rated_items:
                continue

            # Находим пользователей, которые оценили этот товар
            users_who_rated = np.where(self.user_item_matrix[:, item_idx] > 0)[0]

            if len(users_who_rated) == 0:
                continue

            # Вычисляем взвешенный средний рейтинг
            numerator = 0
            denominator = 0

            for other_user_idx in users_who_rated:
                if other_user_idx == user_idx:
                    continue

                similarity = user_similarities[other_user_idx]
                rating = self.user_item_matrix[other_user_idx, item_idx]

                numerator += similarity * rating
                denominator += abs(similarity)

            if denominator > 0:
                predicted_rating = numerator / denominator
                item_id = self.item_ids[item_idx]
                predictions[item_id] = predicted_rating

        # Сортируем и возвращаем top_n
        recommendations = sorted(predictions.items(),
                               key=lambda x: x[1], reverse=True)[:top_n]

        return recommendations

    def _recommend_item_based(self, user_id: int, top_n: int) -> List[Tuple[int, float]]:
        """Рекомендации на основе похожих товаров"""
        user_idx = self.user_id_to_idx[user_id]

        # Получаем товары, которые пользователь уже оценил
        rated_items_idx = np.where(self.user_item_matrix[user_idx] > 0)[0]
        rated_items = set(rated_items_idx)

        # Предсказываем рейтинги для неоцененных товаров
        predictions = {}

        for item_idx in range(len(self.item_ids)):
            if item_idx in rated_items:
                continue

            # Получаем сходство с оцененными товарами
            numerator = 0
            denominator = 0

            for rated_item_idx in rated_items_idx:
                similarity = self.similarity_matrix[item_idx, rated_item_idx]
                rating = self.user_item_matrix[user_idx, rated_item_idx]

                numerator += similarity * rating
                denominator += abs(similarity)

            if denominator > 0:
                predicted_rating = numerator / denominator
                item_id = self.item_ids[item_idx]
                predictions[item_id] = predicted_rating

        # Сортируем и возвращаем top_n
        recommendations = sorted(predictions.items(),
                               key=lambda x: x[1], reverse=True)[:top_n]

        return recommendations

    def predict_rating(self, user_id: int, item_id: int) -> float:
        """
        Предсказать рейтинг для пары пользователь-товар

        Args:
            user_id: ID пользователя
            item_id: ID товара

        Returns:
            Предсказанный рейтинг
        """
        if not self.is_fitted:
            self.fit()

        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        user_idx = self.user_id_to_idx[user_id]
        item_idx = self.item_id_to_idx[item_id]

        # Если уже есть рейтинг, возвращаем его
        if self.user_item_matrix[user_idx, item_idx] > 0:
            return self.user_item_matrix[user_idx, item_idx]

        if self.mode == 'user-based':
            # User-based prediction
            user_similarities = self.similarity_matrix[user_idx]
            users_who_rated = np.where(self.user_item_matrix[:, item_idx] > 0)[0]

            if len(users_who_rated) == 0:
                return 0.0

            numerator = 0
            denominator = 0

            for other_user_idx in users_who_rated:
                if other_user_idx == user_idx:
                    continue

                similarity = user_similarities[other_user_idx]
                rating = self.user_item_matrix[other_user_idx, item_idx]

                numerator += similarity * rating
                denominator += abs(similarity)

            return numerator / denominator if denominator > 0 else 0.0

        else:  # item-based
            rated_items_idx = np.where(self.user_item_matrix[user_idx] > 0)[0]

            if len(rated_items_idx) == 0:
                return 0.0

            numerator = 0
            denominator = 0

            for rated_item_idx in rated_items_idx:
                similarity = self.similarity_matrix[item_idx, rated_item_idx]
                rating = self.user_item_matrix[user_idx, rated_item_idx]

                numerator += similarity * rating
                denominator += abs(similarity)

            return numerator / denominator if denominator > 0 else 0.0
