"""
Демонстрация работы рекомендательной системы
"""
import sys
import os

# Добавляем корневую директорию проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recommender import HybridRecommender, ContentBasedRecommender, CollaborativeRecommender


def demo_movie_recommendations():
    """Демо: рекомендации фильмов"""
    print("=" * 80)
    print("ДЕМОНСТРАЦИЯ: Рекомендации фильмов")
    print("=" * 80)

    # Создаем гибридную систему
    recommender = HybridRecommender(
        content_weight=0.6,
        collaborative_weight=0.4,
        collaborative_mode='user-based'
    )

    # Добавляем пользователей
    print("\n1. Добавление пользователей...")
    recommender.add_user(1, preferences={'genre': 'action', 'decade': '2010s'})
    recommender.add_user(2, preferences={'genre': 'comedy', 'decade': '2000s'})
    recommender.add_user(3, preferences={'genre': 'action', 'decade': '2010s'})
    recommender.add_user(4, preferences={'genre': 'drama', 'decade': '2020s'})
    print("   Добавлено 4 пользователя")

    # Добавляем фильмы
    print("\n2. Добавление фильмов...")
    movies = [
        (101, {'genre': 'action', 'decade': '2010s', 'director': 'Nolan'},
         {'title': 'Inception', 'year': 2010}),
        (102, {'genre': 'action', 'decade': '2010s', 'director': 'Russo'},
         {'title': 'Avengers', 'year': 2012}),
        (103, {'genre': 'comedy', 'decade': '2000s', 'director': 'Apatow'},
         {'title': 'Superbad', 'year': 2007}),
        (104, {'genre': 'drama', 'decade': '2020s', 'director': 'Villeneuve'},
         {'title': 'Dune', 'year': 2021}),
        (105, {'genre': 'action', 'decade': '2020s', 'director': 'Miller'},
         {'title': 'Mad Max: Fury Road', 'year': 2015}),
        (106, {'genre': 'comedy', 'decade': '2010s', 'director': 'Lord'},
         {'title': '22 Jump Street', 'year': 2014}),
        (107, {'genre': 'action', 'decade': '2010s', 'director': 'Nolan'},
         {'title': 'The Dark Knight', 'year': 2008}),
        (108, {'genre': 'drama', 'decade': '2020s', 'director': 'Gerwig'},
         {'title': 'Little Women', 'year': 2019}),
    ]

    for item_id, features, metadata in movies:
        recommender.add_item(item_id, features, metadata)
    print(f"   Добавлено {len(movies)} фильмов")

    # Добавляем рейтинги
    print("\n3. Добавление рейтингов...")
    ratings = [
        (1, 101, 5.0),  # User 1 любит Inception
        (1, 102, 4.5),  # User 1 любит Avengers
        (1, 107, 5.0),  # User 1 любит Dark Knight
        (2, 103, 5.0),  # User 2 любит Superbad
        (2, 106, 4.5),  # User 2 любит 22 Jump Street
        (3, 101, 5.0),  # User 3 любит Inception
        (3, 102, 4.8),  # User 3 любит Avengers
        (3, 105, 4.0),  # User 3 любит Mad Max
        (4, 104, 5.0),  # User 4 любит Dune
        (4, 108, 4.5),  # User 4 любит Little Women
    ]

    for user_id, item_id, rating in ratings:
        recommender.add_rating(user_id, item_id, rating)
    print(f"   Добавлено {len(ratings)} рейтингов")

    # Получаем рекомендации для разных пользователей
    print("\n4. Получение рекомендаций...")
    print("\n" + "-" * 80)

    for user_id in [1, 2, 4]:
        print(f"\nРекомендации для пользователя {user_id}:")

        # Показываем его предпочтения
        user = recommender.users[user_id]
        print(f"  Предпочтения: {user.preferences}")

        # Показываем его рейтинги
        user_ratings = [(r.item_id, r.rating) for r in recommender.ratings if r.user_id == user_id]
        print(f"  Оценил фильмов: {len(user_ratings)}")
        for item_id, rating in user_ratings:
            movie = recommender.items[item_id]
            print(f"    - {movie.metadata['title']}: {rating}/5.0")

        # Получаем рекомендации
        recommendations = recommender.recommend(user_id, top_n=3)
        print(f"\n  Рекомендуемые фильмы:")
        for item_id, score in recommendations:
            movie = recommender.items[item_id]
            print(f"    - {movie.metadata['title']} ({movie.metadata['year']}) - Score: {score:.3f}")
            print(f"      Жанр: {movie.features['genre']}, Режиссер: {movie.features['director']}")


def demo_product_recommendations():
    """Демо: рекомендации товаров"""
    print("\n\n" + "=" * 80)
    print("ДЕМОНСТРАЦИЯ: Рекомендации товаров")
    print("=" * 80)

    # Создаем content-based систему для новых пользователей
    recommender = ContentBasedRecommender()

    # Добавляем пользователей
    print("\n1. Добавление пользователей...")
    recommender.add_user(1, preferences={'category': 'electronics', 'price_range': 'high'})
    recommender.add_user(2, preferences={'category': 'books', 'price_range': 'low'})
    print("   Добавлено 2 пользователя")

    # Добавляем товары
    print("\n2. Добавление товаров...")
    products = [
        (201, {'category': 'electronics', 'price_range': 'high', 'brand': 'Apple'},
         {'name': 'iPhone 15', 'price': 999}),
        (202, {'category': 'electronics', 'price_range': 'high', 'brand': 'Samsung'},
         {'name': 'Galaxy S24', 'price': 899}),
        (203, {'category': 'electronics', 'price_range': 'medium', 'brand': 'Sony'},
         {'name': 'WH-1000XM5', 'price': 399}),
        (204, {'category': 'books', 'price_range': 'low', 'genre': 'fiction'},
         {'name': '1984', 'price': 15}),
        (205, {'category': 'books', 'price_range': 'low', 'genre': 'non-fiction'},
         {'name': 'Sapiens', 'price': 18}),
        (206, {'category': 'electronics', 'price_range': 'high', 'brand': 'Apple'},
         {'name': 'MacBook Pro', 'price': 1999}),
    ]

    for item_id, features, metadata in products:
        recommender.add_item(item_id, features, metadata)
    print(f"   Добавлено {len(products)} товаров")

    # Добавляем рейтинги
    print("\n3. Добавление рейтингов...")
    ratings = [
        (1, 201, 5.0),
        (1, 203, 4.0),
        (2, 204, 5.0),
        (2, 205, 4.5),
    ]

    for user_id, item_id, rating in ratings:
        recommender.add_rating(user_id, item_id, rating)
    print(f"   Добавлено {len(ratings)} рейтингов")

    # Получаем рекомендации
    print("\n4. Получение рекомендаций...")
    print("\n" + "-" * 80)

    for user_id in [1, 2]:
        print(f"\nРекомендации для пользователя {user_id}:")
        user = recommender.users[user_id]
        print(f"  Предпочтения: {user.preferences}")

        recommendations = recommender.recommend(user_id, top_n=3)
        print(f"\n  Рекомендуемые товары:")
        for item_id, score in recommendations:
            product = recommender.items[item_id]
            print(f"    - {product.metadata['name']}: ${product.metadata['price']}")
            print(f"      Категория: {product.features['category']}, Score: {score:.3f}")


def demo_collaborative_filtering():
    """Демо: коллаборативная фильтрация"""
    print("\n\n" + "=" * 80)
    print("ДЕМОНСТРАЦИЯ: Collaborative Filtering (User-Based)")
    print("=" * 80)

    # Создаем collaborative систему
    recommender = CollaborativeRecommender(mode='user-based')

    # Добавляем пользователей и товары
    print("\n1. Создание датасета...")
    for i in range(1, 6):
        recommender.add_user(i)

    for i in range(101, 111):
        recommender.add_item(i)

    print("   Добавлено 5 пользователей и 10 товаров")

    # Добавляем рейтинги (матрица user-item)
    print("\n2. Добавление рейтингов...")
    ratings = [
        # User 1 любит товары 101, 102, 103
        (1, 101, 5.0), (1, 102, 4.0), (1, 103, 5.0),
        # User 2 похож на User 1
        (2, 101, 5.0), (2, 102, 4.5), (2, 104, 3.0),
        # User 3 любит другие товары
        (3, 105, 5.0), (3, 106, 4.5), (3, 107, 4.0),
        # User 4 похож на User 3
        (4, 105, 4.5), (4, 106, 5.0), (4, 108, 4.0),
        # User 5 смешанные предпочтения
        (5, 101, 3.0), (5, 105, 4.0), (5, 109, 5.0),
    ]

    for user_id, item_id, rating in ratings:
        recommender.add_rating(user_id, item_id, rating)
    print(f"   Добавлено {len(ratings)} рейтингов")

    # Обучаем модель
    print("\n3. Обучение модели...")
    recommender.fit()
    print("   Модель обучена!")

    # Находим похожих пользователей
    print("\n4. Поиск похожих пользователей...")
    similar_users = recommender.get_similar_users(1, top_n=3)
    print(f"\nПользователи, похожие на User 1:")
    for user_id, similarity in similar_users:
        print(f"  - User {user_id}: сходство {similarity:.3f}")

    # Получаем рекомендации
    print("\n5. Получение рекомендаций...")
    recommendations = recommender.recommend(1, top_n=5)
    print(f"\nРекомендации для User 1:")
    for item_id, score in recommendations:
        print(f"  - Товар {item_id}: предсказанный рейтинг {score:.3f}")


def main():
    """Основная функция"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "РЕКОМЕНДАТЕЛЬНАЯ СИСТЕМА" + " " * 34 + "║")
    print("║" + " " * 25 + "Демонстрация работы" + " " * 34 + "║")
    print("╚" + "=" * 78 + "╝")

    # Запускаем демо
    demo_movie_recommendations()
    demo_product_recommendations()
    demo_collaborative_filtering()

    print("\n\n" + "=" * 80)
    print("Демонстрация завершена!")
    print("=" * 80)
    print("\nИспользуйте эти примеры для создания своих рекомендательных систем.")
    print("Документация доступна в README.md")
    print()


if __name__ == "__main__":
    main()
