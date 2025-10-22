# Рекомендательная система

Полноценная рекомендательная система с поддержкой различных алгоритмов рекомендаций.

## Возможности

- **Content-Based Filtering** - рекомендации на основе характеристик товаров/контента
- **Collaborative Filtering** - рекомендации на основе поведения похожих пользователей
- **Hybrid Recommender** - комбинированный подход для улучшенной точности

## Установка

```bash
pip install -r requirements.txt
```

## Структура проекта

```
recom-sys/
├── recommender/          # Основной модуль рекомендательной системы
│   ├── __init__.py
│   ├── models.py         # Модели данных
│   ├── content_based.py  # Content-Based фильтрация
│   ├── collaborative.py  # Collaborative фильтрация
│   └── hybrid.py         # Гибридный подход
├── examples/             # Примеры использования
│   └── demo.py
├── tests/                # Тесты
│   └── test_recommender.py
├── requirements.txt
└── README.md
```

## Быстрый старт

```python
from recommender import HybridRecommender

# Инициализация системы
recommender = HybridRecommender()

# Добавление пользователей и товаров
recommender.add_user(user_id=1, preferences={'category': 'electronics'})
recommender.add_item(item_id=101, features={'category': 'electronics', 'price': 500})

# Добавление рейтинга
recommender.add_rating(user_id=1, item_id=101, rating=5.0)

# Получение рекомендаций
recommendations = recommender.recommend(user_id=1, top_n=5)
print(recommendations)
```

## Алгоритмы

### Content-Based Filtering

Рекомендует товары на основе их характеристик и предпочтений пользователя. Использует косинусное сходство для определения похожести между товарами.

### Collaborative Filtering

Использует user-item матрицу для поиска похожих пользователей и рекомендации товаров на основе их предпочтений.

### Hybrid Approach

Комбинирует оба подхода для получения более точных рекомендаций, используя взвешенное среднее оценок.

## Примеры

Смотрите папку `examples/` для полных примеров использования.

## Тестирование

```bash
python -m pytest tests/
```

## Лицензия

MIT
