# Учёт оборудования колледжа
# Бармасов Никита 3ис3

Небольшой проект: сайт со списком учебного оборудования (проекторы, ноутбуки, принтеры),
API для добавления/изменения/удаления и база PostgreSQL. Всё запускается в Docker.

Сервисы:
- frontend — сайт на Next.js, http://localhost:3000
- app — API на FastAPI, http://localhost:8000 (Swagger: http://localhost:8000/docs)
- db — PostgreSQL 17, данные в томе db_data

## Запуск

    cp .env.example .env
    docker compose up -d --build
    docker compose ps

Остановка: `docker compose down` (с удалением данных: `docker compose down -v`)

## Тесты

- `api/tests/test_api.py` — автотесты API на pytest (8 тестов)
- `bruno/` — коллекция Bruno (запуск: `cd bruno && bru run --env Local`)

## CI/CD

Файл `.github/workflows/ci.yml` (GitHub Actions). Запускается при push и pull request в main:
1. **test** — pytest с базой PostgreSQL;
2. **docker** — сборка образов, запуск через docker compose, тесты Bruno, проверка сайта;
3. при push готовые образы сохраняются как артефакт `docker-images`.
