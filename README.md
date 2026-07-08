# Backend Test — Платёжный сервис (FastAPI + PostgreSQL)

<!-- Замените OWNER/REPO на свой путь после публикации на GitHub -->
![CI](https://github.com/OWNER/REPO/actions/workflows/ci.yml/badge.svg)

Асинхронный REST API для работы с пользователями, счетами и платежами.
Обработка вебхуков от «сторонней платёжной системы» с проверкой подписи.

## Стек

- **Python 3.12**, **FastAPI** (async)
- **PostgreSQL 16**, **SQLAlchemy 2** (async, `asyncpg`)
- **Alembic** — миграции
- **JWT** (`python-jose`), **bcrypt** (`passlib`) — авторизация
- **Docker Compose**

> В ТЗ рекомендован Sanic и допускается альтернативный фреймворк (кроме Django).
> Здесь выбран FastAPI — тоже полностью асинхронный, что укладывается в требования.

## Архитектура

Слоистая структура:

```
app/
├── api/            # роуты (auth, users, payments, webhook, admin)
├── services/       # бизнес-логика
├── repositories/   # доступ к БД
├── models/         # ORM-модели SQLAlchemy
├── schemas/        # Pydantic-схемы (валидация/сериализация)
└── core/           # config, database, security, dependencies
alembic/            # миграции, включая seed тестовых данных
```

## Учётные данные по умолчанию

Создаются в миграции `a1b2c3d4e5f6_seed_test_data`:

| Роль          | Email               | Password   |
|---------------|---------------------|------------|
| Пользователь  | `user@example.com`  | `user123`  |
| Администратор | `admin@example.com` | `admin123` |

У тестового пользователя (`id=1`) есть счёт `id=1` с балансом `0`.

---

## Запуск через Docker Compose (рекомендуется)

```bash
# 1. Создать .env из примера (значения по умолчанию рабочие)
cp .env.example .env

# 2. Поднять сервисы (postgres + app). Миграции применяются автоматически
docker compose up --build
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

Контейнер приложения на старте выполняет `alembic upgrade head`, поэтому схема и
тестовые данные создаются сами.

---

## Запуск без Docker (локально)

Нужен запущенный PostgreSQL.

```bash
# 1. Виртуальное окружение и зависимости
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. .env: для локального запуска укажите хост локальной БД
cp .env.example .env
# в .env поменяйте:  DB_HOST=localhost

# 3. Создать базу (если ещё нет), имя из .env — backend_test
createdb backend_test   # или через psql: CREATE DATABASE backend_test;

# 4. Применить миграции (создаёт таблицы + тестовые данные)
alembic upgrade head

# 5. Запустить приложение
uvicorn app.main:app --reload
```

---

## Тесты

Тесты работают на in-memory SQLite и не требуют запущенного PostgreSQL:

```bash
pip install -r requirements.txt
pytest
```

Покрыты: авторизация, доступ по ролям, обработка вебхука (подпись,
идемпотентность, автосоздание счёта) и админские операции.
На каждый push/PR тесты и миграции прогоняются в GitHub Actions (`.github/workflows/ci.yml`).

---

## Основные эндпоинты

Полное описание — в Swagger (`/docs`).

### Аутентификация
- `POST /auth/register` — регистрация пользователя (создаётся счёт)
- `POST /auth/login` — вход, возвращает `access_token` (Bearer)

### Пользователь (нужен токен)
- `GET /users/me` — свои данные (id, email, full_name, role)
- `GET /users/me/accounts` — список своих счетов и балансов
- `GET /users/me/payments` — список своих платежей

### Администратор (нужен токен админа)
- `GET /admin/me` — свои данные
- `GET /admin/users` — список пользователей с их счетами и балансами
- `POST /admin/users` — создать пользователя
- `PUT /admin/users/{id}` — обновить пользователя
- `DELETE /admin/users/{id}` — удалить пользователя (каскадно со счетами/платежами)

### Вебхук платёжной системы
- `POST /webhook/payment` — обработка пополнения

---

## Как работает вебхук

Тело запроса:

```json
{
  "transaction_id": "test-tx-001",
  "user_id": 1,
  "account_id": 1,
  "amount": 100,
  "signature": "118c9e2fd3e659bea2370a269c56de60755af6b0017c3ec3bf6084bc08e88086"
}
```

Обработка:
1. Проверяется подпись.
2. Проверяется существование пользователя; если счёта `account_id` нет — он создаётся.
3. Транзакция сохраняется в БД (`transaction_id` уникален).
4. Сумма зачисляется на баланс счёта.

Повторный вызов с тем же `transaction_id` отклоняется — начисление происходит один раз.

### Формирование подписи

`SHA256` от конкатенации значений в алфавитном порядке ключей + секретный ключ:

```
sha256(f"{account_id}{amount}{transaction_id}{user_id}{SECRET_KEY}")
```

Пример выше рассчитан для `SECRET_KEY=super_secret_key_123456` (значение из `.env.example`).
При смене `SECRET_KEY` подпись нужно пересчитать.

### Пример вызова

```bash
curl -X POST http://localhost:8000/webhook/payment \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test-tx-001",
    "user_id": 1,
    "account_id": 1,
    "amount": 100,
    "signature": "118c9e2fd3e659bea2370a269c56de60755af6b0017c3ec3bf6084bc08e88086"
  }'
```

---

## Переменные окружения (`.env`)

| Переменная                    | Назначение                          |
|-------------------------------|-------------------------------------|
| `POSTGRES_USER/PASSWORD/DB`   | параметры контейнера postgres       |
| `DB_HOST`                     | `db` для Docker, `localhost` локально|
| `DB_PORT/DB_NAME/DB_USER/DB_PASSWORD` | подключение приложения к БД  |
| `SECRET_KEY`                  | секрет для JWT и подписи вебхука     |
| `ALGORITHM`                   | алгоритм JWT (`HS256`)              |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | срок жизни токена                   |
