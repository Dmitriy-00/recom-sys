# API Guide

Подробное руководство по использованию REST API рекомендательной системы.

## Базовый URL

```
http://localhost:8000/api/v1
```

## Аутентификация

В текущей версии аутентификация не требуется (для разработки).

---

## Materials API

### GET /materials/

Получить список всех материалов с фильтрацией.

**Query Parameters:**
- `material_type` (optional): movie, book, или game
- `concept` (optional): фильтр по концепту
- `min_rating` (optional): минимальный рейтинг (1-10)
- `limit` (optional): максимальное количество результатов (default: 50)

**Пример:**
```bash
GET /materials/?material_type=movie&min_rating=8
```

### GET /materials/{material_id}

Получить конкретный материал по ID.

### POST /materials/

Создать новый материал.

**Request Body:**
```json
{
  "title": "Example Movie",
  "material_type": "movie",
  "description": "An example movie for testing",
  "concepts": ["consciousness", "reality"],
  "topics": ["philosophy", "science-fiction"],
  "perspective": "philosophical-inquiry",
  "structural_params": {
    "asl": 6.0,
    "color_palette": "neutral",
    "intensity": 7.0
  },
  "worldview_challenge": 8.0,
  "critical_thinking": 8.5,
  "transformative_potential": 8.2,
  "author_director": "Jane Director",
  "year": 2023,
  "duration_minutes": 120,
  "emotional_load": 6.5
}
```

### PUT /materials/{material_id}

Обновить существующий материал.

### DELETE /materials/{material_id}

Удалить материал.

### GET /materials/{material_id}/similar

Найти похожие материалы.

**Query Parameters:**
- `limit` (optional): количество результатов (default: 5)

---

## Users API

### GET /users/

Получить список всех пользователей.

### GET /users/{user_id}

Получить конкретного пользователя.

### POST /users/

Создать нового пользователя.

**Request Body:**
```json
{
  "username": "alice_wonder",
  "email": "alice@example.com",
  "cognitive_style": "analytical"
}
```

**Cognitive Styles:**
- `analytical` - аналитический
- `visual` - визуальный
- `empathetic` - эмпатический
- `kinesthetic` - кинестетический

### PUT /users/{user_id}

Обновить профиль пользователя.

### POST /users/{user_id}/rate

Оценить завершенный материал.

**Request Body:**
```json
{
  "material_id": "arrival_2016",
  "rating": 9.0,
  "transformation_delta": 5.0
}
```

### POST /users/{user_id}/skip/{material_id}

Пропустить материал.

### DELETE /users/{user_id}

Удалить пользователя.

---

## Recommendations API

### GET /recommendations/{user_id}

Получить персонализированные рекомендации.

**Query Parameters:**
- `top_k` (optional): количество рекомендаций (default: 10, max: 50)
- `min_score` (optional): минимальный скор (default: 0.4)
- `material_type` (optional): фильтр по типу материала

**Response:**
```json
[
  {
    "material": { /* Material object */ },
    "overall_score": 0.82,
    "content_fit": 0.85,
    "structural_fit": 0.78,
    "transformative_potential": 0.83,
    "reasoning": "Strongly aligns with your interests; Perfect fit for analytical cognitive style; High transformative potential"
  }
]
```

### GET /recommendations/{user_id}/next

Получить одну лучшую рекомендацию.

**Response:**
```json
{
  "material": { /* Material object */ },
  "overall_score": 0.87,
  "content_fit": 0.90,
  "structural_fit": 0.85,
  "transformative_potential": 0.86,
  "reasoning": "Perfect match for your profile"
}
```

### POST /recommendations/{user_id}/score/{material_id}

Оценить конкретный материал для пользователя.

**Response:**
```json
{
  "material_id": "arrival_2016",
  "material_title": "Arrival",
  "overall_score": 0.82,
  "content_fit": 0.85,
  "structural_fit": 0.78,
  "transformative_potential": 0.83
}
```

---

## Programs API

### POST /programs/

Создать персонализированную программу обучения.

**Request Body:**
```json
{
  "user_id": "user_123",
  "target_concepts": ["determinism", "free-will", "consciousness"],
  "program_length": 5,
  "title": "Introduction to Philosophy of Mind",
  "description": "A curated journey through key concepts"
}
```

**Response:**
```json
{
  "id": "program_xyz",
  "user_id": "user_123",
  "title": "Introduction to Philosophy of Mind",
  "description": "A curated journey through key concepts",
  "target_concepts": ["determinism", "free-will", "consciousness"],
  "steps": [
    {
      "step_number": 1,
      "material_id": "arrival_2016",
      "material_title": "Arrival",
      "material_type": "movie",
      "reasoning": "Starting with foundational concepts; moderate challenge level; visual medium for engagement",
      "content_fit_score": 0.85,
      "structural_fit_score": 0.78,
      "transformative_score": 0.82,
      "overall_score": 0.817,
      "completed": false,
      "pre_reflection_questions": [
        "What do you already know about linguistic-relativity?",
        "What are your current beliefs on this subject?"
      ],
      "post_reflection_questions": [
        "How did 'Arrival' challenge your existing beliefs?",
        "What was the most surprising insight you gained?"
      ]
    }
    // ... more steps
  ],
  "total_duration_minutes": 720,
  "expected_transformation_gain": 25.5,
  "is_active": true
}
```

### GET /programs/user/{user_id}

Получить все программы пользователя.

**Query Parameters:**
- `active_only` (optional): только активные программы (default: true)

### GET /programs/{program_id}

Получить конкретную программу.

### POST /programs/{program_id}/start

Начать выполнение программы.

### POST /programs/{program_id}/complete-step

Завершить шаг программы.

**Request Body:**
```json
{
  "step_number": 1,
  "rating": 8.5
}
```

### POST /programs/{program_id}/pause

Приостановить программу.

### POST /programs/{program_id}/resume

Возобновить программу.

### GET /programs/{program_id}/next-step

Получить следующий незавершенный шаг.

### DELETE /programs/{program_id}

Удалить программу.

---

## Формулы скоринга

### Overall Score

```
Score = 0.4 × Content_Fit + 0.4 × Structural_Fit + 0.2 × Transformative_Potential
```

### Content Fit

```
Content_Fit = 0.5 × Concept_Overlap + 0.3 × Topic_Overlap + 0.2 × Perspective_Alignment
```

### Structural Fit

Зависит от когнитивного стиля пользователя и структурных параметров материала:

- **Movies**: ASL, color palette, composition
- **Books**: complexity, tempo, metaphor density
- **Games**: player agency, branching, moral ambiguity

### Transformative Potential

```
Transformative = 0.5 × Intrinsic_Potential + 0.3 × Goal_Alignment + 0.2 × Challenge_Level
```

---

## Фильтрация

Система автоматически фильтрует:

1. **Триггеры**: материалы, содержащие триггеры пользователя
2. **Эмоциональная нагрузка**: материалы, превышающие текущую емкость
3. **Завершенные материалы**: уже просмотренные

---

## Статус коды

- `200 OK` - успешный запрос
- `201 Created` - ресурс создан
- `204 No Content` - успешное удаление
- `400 Bad Request` - невалидные данные
- `404 Not Found` - ресурс не найден
- `500 Internal Server Error` - ошибка сервера

---

## Примеры использования Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Создать пользователя
response = requests.post(f"{BASE_URL}/users/", json={
    "username": "alice",
    "email": "alice@example.com",
    "cognitive_style": "analytical"
})
user = response.json()
user_id = user["id"]

# Получить рекомендации
response = requests.get(
    f"{BASE_URL}/recommendations/{user_id}",
    params={"top_k": 5, "material_type": "movie"}
)
recommendations = response.json()

for rec in recommendations:
    print(f"{rec['material']['title']}: {rec['overall_score']:.2f}")
    print(f"  Reasoning: {rec['reasoning']}\n")

# Создать программу
response = requests.post(f"{BASE_URL}/programs/", json={
    "user_id": user_id,
    "target_concepts": ["consciousness", "reality"],
    "program_length": 3
})
program = response.json()
program_id = program["id"]

# Начать программу
requests.post(f"{BASE_URL}/programs/{program_id}/start")

# Завершить первый шаг
requests.post(f"{BASE_URL}/programs/{program_id}/complete-step", json={
    "step_number": 1,
    "rating": 9.0
})
```

---

## Лимиты и производительность

- Максимальное количество материалов в одном запросе: 100
- Максимальное количество рекомендаций: 50
- Максимальная длина программы: не ограничена
- Timeout запроса: 30 секунд

---

## Интерактивная документация

Полная интерактивная документация доступна по адресу:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
