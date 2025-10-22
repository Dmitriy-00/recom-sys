# Quick Start Guide

Быстрый старт для рекомендательной системы трансформативных материалов.

## Установка и запуск

### Вариант 1: Локальный запуск (самый простой)

```bash
# 1. Установите зависимости
pip install -r requirements.txt

# 2. Запустите сервер
python main.py
```

Сервер запустится на `http://localhost:8000`

API документация доступна на `http://localhost:8000/docs`

### Вариант 2: Docker (рекомендуется для продакшена)

```bash
# Запустите все сервисы (API, PostgreSQL, Redis, Qdrant)
docker-compose up -d

# Проверьте логи
docker-compose logs -f api
```

## Быстрое тестирование API

### 1. Проверка работоспособности

```bash
curl http://localhost:8000/health
```

### 2. Получить список материалов

```bash
curl http://localhost:8000/api/v1/materials/
```

### 3. Получить список пользователей

```bash
curl http://localhost:8000/api/v1/users/
```

### 4. Получить рекомендации для пользователя

```bash
curl http://localhost:8000/api/v1/recommendations/user_analytical_1
```

### 5. Создать персонализированную программу

```bash
curl -X POST http://localhost:8000/api/v1/programs/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_analytical_1",
    "target_concepts": ["determinism", "consciousness"],
    "program_length": 5,
    "title": "My Learning Path"
  }'
```

## Использование через интерфейс Swagger

1. Откройте браузер и перейдите на `http://localhost:8000/docs`
2. Вы увидите интерактивную документацию API
3. Можете тестировать все эндпоинты прямо в браузере

## Примеры использования

### Создание нового пользователя

```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "cognitive_style": "analytical"
  }'
```

### Получение рекомендаций с фильтрами

```bash
# Только фильмы
curl "http://localhost:8000/api/v1/recommendations/user_analytical_1?material_type=movie"

# Топ-5 с минимальным скором 0.6
curl "http://localhost:8000/api/v1/recommendations/user_analytical_1?top_k=5&min_score=0.6"
```

### Создание и прохождение программы

```bash
# 1. Создать программу
curl -X POST http://localhost:8000/api/v1/programs/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_analytical_1",
    "target_concepts": ["determinism"],
    "program_length": 3
  }' > program.json

# 2. Получить ID программы из ответа
PROGRAM_ID=$(cat program.json | grep -o '"id":"[^"]*"' | cut -d'"' -f4)

# 3. Начать программу
curl -X POST "http://localhost:8000/api/v1/programs/$PROGRAM_ID/start"

# 4. Завершить шаг
curl -X POST "http://localhost:8000/api/v1/programs/$PROGRAM_ID/complete-step" \
  -H "Content-Type: application/json" \
  -d '{
    "step_number": 1,
    "rating": 8.5
  }'
```

## Запуск тестов

```bash
# Запустить все тесты
pytest

# С покрытием кода
pytest --cov=recommender --cov-report=html

# Открыть отчет о покрытии
open htmlcov/index.html
```

## Структура проекта

```
recom-sys/
├── recommender/          # Основной пакет
│   ├── models/          # Модели данных
│   ├── core/            # Алгоритмы рекомендаций
│   ├── api/             # FastAPI endpoints
│   └── utils/           # Утилиты
├── data/                # Seed данные
├── tests/               # Тесты
├── main.py              # Точка входа
└── requirements.txt     # Зависимости
```

## Когнитивные стили пользователей

При создании пользователя выберите один из стилей:

- `analytical` - Аналитический (сложные нарративы, высокая complexity)
- `visual` - Визуальный (медленный монтаж, визуальная сложность)
- `empathetic` - Эмпатический (глубокие персонажи, эмоциональные траектории)
- `kinesthetic` - Кинестетический (быстрый темп, высокая agency)

## Примеры материалов

В системе предзагружены следующие материалы:

**Фильмы:**
- Arrival (2016) - Linguistic relativity, determinism
- Primer (2004) - Time travel, causality
- Before Sunrise (1995) - Connection, existentialism

**Книги:**
- Sapiens - История человечества
- Gödel, Escher, Bach - Сознание и формальные системы
- The Alchemist - Личная легенда

**Игры:**
- The Stanley Parable - Free will, meta-fiction
- Papers, Please - Moral compromise, bureaucracy
- Disco Elysium - Identity, political philosophy

## Остановка сервиса

### Локальный запуск
Нажмите `Ctrl+C` в терминале

### Docker
```bash
docker-compose down

# С удалением данных
docker-compose down -v
```

## Дальнейшие шаги

1. Изучите API документацию: http://localhost:8000/docs
2. Добавьте свои материалы через API
3. Создайте пользователей с разными когнитивными стилями
4. Тестируйте рекомендации и программы
5. Изучите код алгоритмов в `recommender/core/`

## Поддержка

Если возникли проблемы:
1. Проверьте логи: `docker-compose logs api`
2. Убедитесь, что все порты свободны (8000, 5432, 6379, 6333)
3. Проверьте версию Python: требуется Python 3.11+
