"""
Тесты для рекомендательной системы
"""
import unittest
import sys
import os

# Добавляем корневую директорию проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recommender import (
    User, Item, Rating,
    ContentBasedRecommender,
    CollaborativeRecommender,
    HybridRecommender
)


class TestModels(unittest.TestCase):
    """Тесты для моделей данных"""

    def test_user_creation(self):
        """Тест создания пользователя"""
        user = User(user_id=1, preferences={'genre': 'action'})
        self.assertEqual(user.user_id, 1)
        self.assertEqual(user.preferences['genre'], 'action')

    def test_item_creation(self):
        """Тест создания товара"""
        item = Item(item_id=101, features={'category': 'electronics'})
        self.assertEqual(item.item_id, 101)
        self.assertEqual(item.features['category'], 'electronics')

    def test_rating_creation(self):
        """Тест создания рейтинга"""
        rating = Rating(user_id=1, item_id=101, rating=5.0)
        self.assertEqual(rating.user_id, 1)
        self.assertEqual(rating.item_id, 101)
        self.assertEqual(rating.rating, 5.0)

    def test_rating_validation(self):
        """Тест валидации рейтинга"""
        with self.assertRaises(ValueError):
            Rating(user_id=1, item_id=101, rating=-1.0)


class TestContentBasedRecommender(unittest.TestCase):
    """Тесты для Content-Based рекомендателя"""

    def setUp(self):
        """Подготовка тестовых данных"""
        self.recommender = ContentBasedRecommender()

        # Добавляем пользователей
        self.recommender.add_user(1, preferences={'genre': 'action'})
        self.recommender.add_user(2, preferences={'genre': 'comedy'})

        # Добавляем товары
        self.recommender.add_item(101, features={'genre': 'action', 'year': 2020})
        self.recommender.add_item(102, features={'genre': 'action', 'year': 2021})
        self.recommender.add_item(103, features={'genre': 'comedy', 'year': 2020})
        self.recommender.add_item(104, features={'genre': 'drama', 'year': 2022})

    def test_add_user(self):
        """Тест добавления пользователя"""
        self.assertEqual(len(self.recommender.users), 2)
        self.assertIn(1, self.recommender.users)

    def test_add_item(self):
        """Тест добавления товара"""
        self.assertEqual(len(self.recommender.items), 4)
        self.assertIn(101, self.recommender.items)

    def test_add_rating(self):
        """Тест добавления рейтинга"""
        self.recommender.add_rating(1, 101, 5.0)
        self.assertEqual(len(self.recommender.ratings), 1)
        self.assertEqual(self.recommender.ratings[0].rating, 5.0)

    def test_add_rating_invalid_user(self):
        """Тест добавления рейтинга с несуществующим пользователем"""
        with self.assertRaises(ValueError):
            self.recommender.add_rating(999, 101, 5.0)

    def test_add_rating_invalid_item(self):
        """Тест добавления рейтинга с несуществующим товаром"""
        with self.assertRaises(ValueError):
            self.recommender.add_rating(1, 999, 5.0)

    def test_fit(self):
        """Тест обучения модели"""
        self.recommender.fit()
        self.assertTrue(self.recommender.is_fitted)
        self.assertIsNotNone(self.recommender.item_features_matrix)

    def test_get_similar_items(self):
        """Тест поиска похожих товаров"""
        self.recommender.fit()
        similar = self.recommender.get_similar_items(101, top_n=2)

        self.assertEqual(len(similar), 2)
        # Первый похожий товар должен быть 102 (тот же жанр)
        self.assertEqual(similar[0][0], 102)

    def test_recommend_with_ratings(self):
        """Тест рекомендаций на основе рейтингов"""
        # Пользователь оценивает action фильмы высоко
        self.recommender.add_rating(1, 101, 5.0)
        self.recommender.add_rating(1, 102, 4.5)

        recommendations = self.recommender.recommend(1, top_n=2)

        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)

    def test_recommend_by_preferences(self):
        """Тест рекомендаций на основе предпочтений"""
        recommendations = self.recommender.recommend(1, top_n=2)

        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)

    def test_get_user_profile(self):
        """Тест получения профиля пользователя"""
        self.recommender.add_rating(1, 101, 5.0)
        self.recommender.add_rating(1, 102, 4.0)

        profile = self.recommender.get_user_profile(1)

        self.assertIsInstance(profile, dict)


class TestCollaborativeRecommender(unittest.TestCase):
    """Тесты для Collaborative рекомендателя"""

    def setUp(self):
        """Подготовка тестовых данных"""
        self.recommender = CollaborativeRecommender(mode='user-based')

        # Добавляем пользователей
        for i in range(1, 4):
            self.recommender.add_user(i)

        # Добавляем товары
        for i in range(101, 106):
            self.recommender.add_item(i)

        # Добавляем рейтинги
        ratings = [
            (1, 101, 5.0), (1, 102, 4.0), (1, 103, 3.0),
            (2, 101, 5.0), (2, 102, 4.5), (2, 104, 3.5),
            (3, 103, 5.0), (3, 104, 4.5), (3, 105, 4.0),
        ]
        for user_id, item_id, rating in ratings:
            self.recommender.add_rating(user_id, item_id, rating)

    def test_fit(self):
        """Тест обучения модели"""
        self.recommender.fit()
        self.assertTrue(self.recommender.is_fitted)
        self.assertIsNotNone(self.recommender.user_item_matrix)
        self.assertIsNotNone(self.recommender.similarity_matrix)

    def test_user_based_mode(self):
        """Тест user-based режима"""
        self.assertEqual(self.recommender.mode, 'user-based')
        self.recommender.fit()

        # Проверяем, что user 1 и 2 похожи (оба любят 101 и 102)
        similar_users = self.recommender.get_similar_users(1, top_n=2)
        self.assertIsInstance(similar_users, list)
        self.assertEqual(len(similar_users), 2)

    def test_item_based_mode(self):
        """Тест item-based режима"""
        recommender = CollaborativeRecommender(mode='item-based')

        # Копируем данные
        for user_id in self.recommender.users:
            recommender.add_user(user_id)
        for item_id in self.recommender.items:
            recommender.add_item(item_id)
        for rating in self.recommender.ratings:
            recommender.add_rating(rating.user_id, rating.item_id, rating.rating)

        recommender.fit()

        similar_items = recommender.get_similar_items(101, top_n=2)
        self.assertIsInstance(similar_items, list)

    def test_recommend(self):
        """Тест получения рекомендаций"""
        recommendations = self.recommender.recommend(1, top_n=3)

        self.assertIsInstance(recommendations, list)
        # Должны быть рекомендации для товаров, которые пользователь не оценил
        recommended_items = [item_id for item_id, _ in recommendations]
        self.assertNotIn(101, recommended_items)  # Уже оценил
        self.assertNotIn(102, recommended_items)  # Уже оценил

    def test_predict_rating(self):
        """Тест предсказания рейтинга"""
        self.recommender.fit()

        # Предсказываем рейтинг для товара, который пользователь не оценил
        predicted = self.recommender.predict_rating(1, 104)

        self.assertIsInstance(predicted, float)
        self.assertGreaterEqual(predicted, 0)


class TestHybridRecommender(unittest.TestCase):
    """Тесты для гибридного рекомендателя"""

    def setUp(self):
        """Подготовка тестовых данных"""
        self.recommender = HybridRecommender(
            content_weight=0.5,
            collaborative_weight=0.5
        )

        # Добавляем пользователей
        self.recommender.add_user(1, preferences={'genre': 'action'})
        self.recommender.add_user(2, preferences={'genre': 'comedy'})
        self.recommender.add_user(3, preferences={'genre': 'action'})

        # Добавляем товары
        self.recommender.add_item(101, features={'genre': 'action'})
        self.recommender.add_item(102, features={'genre': 'action'})
        self.recommender.add_item(103, features={'genre': 'comedy'})
        self.recommender.add_item(104, features={'genre': 'drama'})

        # Добавляем рейтинги
        ratings = [
            (1, 101, 5.0), (1, 102, 4.5),
            (2, 103, 5.0),
            (3, 101, 5.0), (3, 102, 4.0),
        ]
        for user_id, item_id, rating in ratings:
            self.recommender.add_rating(user_id, item_id, rating)

    def test_weighted_strategy(self):
        """Тест взвешенной стратегии"""
        recommendations = self.recommender.recommend(1, top_n=2, strategy='weighted')

        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)

    def test_switching_strategy(self):
        """Тест стратегии переключения"""
        # С небольшим количеством рейтингов должен использоваться content-based
        recommendations = self.recommender.recommend(1, top_n=2, strategy='switching')

        self.assertIsInstance(recommendations, list)

    def test_cascade_strategy(self):
        """Тест каскадной стратегии"""
        recommendations = self.recommender.recommend(1, top_n=2, strategy='cascade')

        self.assertIsInstance(recommendations, list)

    def test_weight_normalization(self):
        """Тест нормализации весов"""
        recommender = HybridRecommender(content_weight=2, collaborative_weight=2)

        # Веса должны быть нормализованы к сумме 1
        self.assertAlmostEqual(
            recommender.content_weight + recommender.collaborative_weight,
            1.0
        )

    def test_invalid_weights(self):
        """Тест валидации весов"""
        # Отрицательные веса должны вызывать ошибку
        with self.assertRaises(ValueError):
            HybridRecommender(content_weight=-1, collaborative_weight=0.5)

        # Оба веса нулевые должны вызывать ошибку
        with self.assertRaises(ValueError):
            HybridRecommender(content_weight=0, collaborative_weight=0)

    def test_evaluate(self):
        """Тест оценки качества"""
        # Тестовые данные
        test_ratings = [
            (1, 103, 3.0),
            (2, 101, 3.0),
        ]

        metrics = self.recommender.evaluate(test_ratings, k=3)

        self.assertIsInstance(metrics, dict)
        self.assertIn('precision@k', metrics)
        self.assertIn('recall@k', metrics)
        self.assertIn('ndcg@k', metrics)


def run_tests():
    """Запуск всех тестов"""
    # Создаем test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Добавляем все тесты
    suite.addTests(loader.loadTestsFromTestCase(TestModels))
    suite.addTests(loader.loadTestsFromTestCase(TestContentBasedRecommender))
    suite.addTests(loader.loadTestsFromTestCase(TestCollaborativeRecommender))
    suite.addTests(loader.loadTestsFromTestCase(TestHybridRecommender))

    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result


if __name__ == '__main__':
    result = run_tests()

    # Выводим итоги
    print("\n" + "=" * 70)
    print(f"Запущено тестов: {result.testsRun}")
    print(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Провалено: {len(result.failures)}")
    print(f"Ошибок: {len(result.errors)}")
    print("=" * 70)

    # Выход с кодом ошибки, если тесты не прошли
    sys.exit(0 if result.wasSuccessful() else 1)
