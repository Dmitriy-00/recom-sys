"""
Hybrid рекомендательная система
Комбинирует Content-Based и Collaborative Filtering для улучшенной точности
"""
import numpy as np
from typing import List, Dict, Tuple, Any

from .models import User, Item, Rating
from .content_based import ContentBasedRecommender
from .collaborative import CollaborativeRecommender


class HybridRecommender:
    """
    Гибридная рекомендательная система

    Комбинирует Content-Based и Collaborative Filtering подходы
    для получения более точных и разнообразных рекомендаций.

    Использует взвешенное среднее оценок от обоих методов.
    """

    def __init__(self, content_weight: float = 0.5,
                 collaborative_weight: float = 0.5,
                 collaborative_mode: str = 'user-based'):
        """
        Args:
            content_weight: Вес content-based рекомендаций (должен быть >= 0)
            collaborative_weight: Вес collaborative рекомендаций (должен быть >= 0)
            collaborative_mode: 'user-based' или 'item-based'
        """
        if content_weight < 0 or collaborative_weight < 0:
            raise ValueError("Weights must be non-negative")

        # Нормализуем веса
        total_weight = content_weight + collaborative_weight
        if total_weight == 0:
            raise ValueError("At least one weight must be non-zero")

        self.content_weight = content_weight / total_weight
        self.collaborative_weight = collaborative_weight / total_weight

        self.content_recommender = ContentBasedRecommender()
        self.collaborative_recommender = CollaborativeRecommender(mode=collaborative_mode)

        self.users: Dict[int, User] = {}
        self.items: Dict[int, Item] = {}
        self.ratings: List[Rating] = []

    def add_user(self, user_id: int, preferences: Dict[str, Any] = None,
                 metadata: Dict[str, Any] = None) -> User:
        """Добавить пользователя"""
        user = User(
            user_id=user_id,
            preferences=preferences or {},
            metadata=metadata or {}
        )
        self.users[user_id] = user

        # Добавляем в оба рекомендателя
        self.content_recommender.add_user(user_id, preferences, metadata)
        self.collaborative_recommender.add_user(user_id, preferences, metadata)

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

        # Добавляем в оба рекомендателя
        self.content_recommender.add_item(item_id, features, metadata)
        self.collaborative_recommender.add_item(item_id, features, metadata)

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

        # Добавляем в оба рекомендателя
        self.content_recommender.add_rating(user_id, item_id, rating, timestamp)
        self.collaborative_recommender.add_rating(user_id, item_id, rating, timestamp)

        return rating_obj

    def recommend(self, user_id: int, top_n: int = 10,
                  strategy: str = 'weighted') -> List[Tuple[int, float]]:
        """
        Получить рекомендации для пользователя

        Args:
            user_id: ID пользователя
            top_n: Количество рекомендаций
            strategy: Стратегия комбинирования:
                - 'weighted': взвешенное среднее оценок
                - 'switching': переключение между методами
                - 'cascade': каскадный подход

        Returns:
            Список кортежей (item_id, score)
        """
        if user_id not in self.users:
            raise ValueError(f"User {user_id} not found")

        if strategy == 'weighted':
            return self._recommend_weighted(user_id, top_n)
        elif strategy == 'switching':
            return self._recommend_switching(user_id, top_n)
        elif strategy == 'cascade':
            return self._recommend_cascade(user_id, top_n)
        else:
            raise ValueError(f"Unknown strategy: {strategy}")

    def _recommend_weighted(self, user_id: int, top_n: int) -> List[Tuple[int, float]]:
        """Взвешенное среднее рекомендаций"""
        # Получаем рекомендации от обоих методов
        content_recs = {}
        collaborative_recs = {}

        try:
            # Content-based рекомендации
            content_results = self.content_recommender.recommend(user_id, top_n * 2)
            for item_id, score in content_results:
                content_recs[item_id] = score
        except Exception as e:
            print(f"Content-based recommender failed: {e}")

        try:
            # Collaborative рекомендации
            collaborative_results = self.collaborative_recommender.recommend(user_id, top_n * 2)
            for item_id, score in collaborative_results:
                collaborative_recs[item_id] = score
        except Exception as e:
            print(f"Collaborative recommender failed: {e}")

        # Если один из методов не дал результатов, используем другой
        if not content_recs and not collaborative_recs:
            return []
        if not content_recs:
            return list(collaborative_recs.items())[:top_n]
        if not collaborative_recs:
            return list(content_recs.items())[:top_n]

        # Нормализуем оценки
        content_recs = self._normalize_scores(content_recs)
        collaborative_recs = self._normalize_scores(collaborative_recs)

        # Комбинируем оценки
        combined_scores = {}
        all_items = set(content_recs.keys()) | set(collaborative_recs.keys())

        for item_id in all_items:
            content_score = content_recs.get(item_id, 0)
            collaborative_score = collaborative_recs.get(item_id, 0)

            combined_score = (
                self.content_weight * content_score +
                self.collaborative_weight * collaborative_score
            )
            combined_scores[item_id] = combined_score

        # Сортируем и возвращаем top_n
        recommendations = sorted(combined_scores.items(),
                               key=lambda x: x[1], reverse=True)[:top_n]

        return recommendations

    def _recommend_switching(self, user_id: int, top_n: int) -> List[Tuple[int, float]]:
        """
        Переключение между методами в зависимости от доступности данных
        Используем collaborative если достаточно данных, иначе content-based
        """
        user_ratings = [r for r in self.ratings if r.user_id == user_id]

        # Порог для переключения на collaborative
        MIN_RATINGS = 5

        if len(user_ratings) >= MIN_RATINGS:
            # Используем collaborative
            try:
                return self.collaborative_recommender.recommend(user_id, top_n)
            except Exception:
                # Fallback на content-based
                return self.content_recommender.recommend(user_id, top_n)
        else:
            # Используем content-based
            try:
                return self.content_recommender.recommend(user_id, top_n)
            except Exception:
                # Fallback на collaborative
                return self.collaborative_recommender.recommend(user_id, top_n)

    def _recommend_cascade(self, user_id: int, top_n: int) -> List[Tuple[int, float]]:
        """
        Каскадный подход: сначала content-based, затем collaborative для улучшения
        """
        # Получаем базовые рекомендации от content-based
        try:
            content_recs = self.content_recommender.recommend(user_id, top_n * 2)
            candidate_items = {item_id for item_id, _ in content_recs}
        except Exception:
            # Если content-based не работает, используем все товары
            candidate_items = set(self.items.keys())

        # Фильтруем уже оцененные товары
        rated_items = {r.item_id for r in self.ratings if r.user_id == user_id}
        candidate_items -= rated_items

        # Используем collaborative для ранжирования кандидатов
        try:
            scores = {}
            for item_id in candidate_items:
                score = self.collaborative_recommender.predict_rating(user_id, item_id)
                if score > 0:
                    scores[item_id] = score

            if scores:
                recommendations = sorted(scores.items(),
                                      key=lambda x: x[1], reverse=True)[:top_n]
                return recommendations
        except Exception:
            pass

        # Fallback на content-based рекомендации
        return content_recs[:top_n]

    def _normalize_scores(self, scores: Dict[int, float]) -> Dict[int, float]:
        """Нормализация оценок в диапазон [0, 1]"""
        if not scores:
            return {}

        values = list(scores.values())
        min_val = min(values)
        max_val = max(values)

        if max_val == min_val:
            return {k: 1.0 for k in scores.keys()}

        normalized = {}
        for item_id, score in scores.items():
            normalized[item_id] = (score - min_val) / (max_val - min_val)

        return normalized

    def evaluate(self, test_ratings: List[Tuple[int, int, float]],
                 k: int = 10) -> Dict[str, float]:
        """
        Оценить качество рекомендаций

        Args:
            test_ratings: Список кортежей (user_id, item_id, rating) для тестирования
            k: Количество рекомендаций для оценки

        Returns:
            Словарь с метриками качества
        """
        from collections import defaultdict

        # Группируем тестовые рейтинги по пользователям
        test_by_user = defaultdict(list)
        for user_id, item_id, rating in test_ratings:
            test_by_user[user_id].append((item_id, rating))

        # Вычисляем метрики
        precision_scores = []
        recall_scores = []
        ndcg_scores = []

        for user_id, user_test_items in test_by_user.items():
            if user_id not in self.users:
                continue

            # Получаем рекомендации
            try:
                recommendations = self.recommend(user_id, top_n=k)
                recommended_items = [item_id for item_id, _ in recommendations]
            except Exception:
                continue

            # Релевантные товары (с высоким рейтингом)
            relevant_items = {item_id for item_id, rating in user_test_items if rating >= 4.0}

            if not relevant_items:
                continue

            # Precision@K
            relevant_recommended = set(recommended_items) & relevant_items
            precision = len(relevant_recommended) / k if k > 0 else 0
            precision_scores.append(precision)

            # Recall@K
            recall = len(relevant_recommended) / len(relevant_items)
            recall_scores.append(recall)

            # NDCG@K
            dcg = 0
            idcg = 0
            for i, item_id in enumerate(recommended_items, 1):
                if item_id in relevant_items:
                    dcg += 1 / np.log2(i + 1)

            for i in range(min(len(relevant_items), k)):
                idcg += 1 / np.log2(i + 2)

            ndcg = dcg / idcg if idcg > 0 else 0
            ndcg_scores.append(ndcg)

        return {
            'precision@k': np.mean(precision_scores) if precision_scores else 0,
            'recall@k': np.mean(recall_scores) if recall_scores else 0,
            'ndcg@k': np.mean(ndcg_scores) if ndcg_scores else 0,
            'f1@k': 2 * np.mean(precision_scores) * np.mean(recall_scores) /
                   (np.mean(precision_scores) + np.mean(recall_scores))
                   if precision_scores and recall_scores and
                   (np.mean(precision_scores) + np.mean(recall_scores)) > 0 else 0
        }
