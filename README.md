# 🏗️ Tender Tracker

**Микросервис для трекинга статусов тендеров**

[![CI](https://github.com/yourusername/tender-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/tender-tracker/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

---

## 📋 О проекте

Микросервис для управления тендерами с полным логированием изменений статусов. Разработан на **FastAPI** с использованием **PostgreSQL** и **Redis**. Поддерживает асинхронную обработку задач через **Celery**.

### 🎯 Функциональность

- ✅ Создание тендера со статусом "Черновик"
- ✅ Обновление статуса тендера (Черновик → Активен → Выигран/Проигран)
- ✅ Полное логирование каждого изменения (кто, когда, почему)
- ✅ История статусов по каждому тендеру
- ✅ Валидация переходов между статусами
- ✅ Асинхронные уведомления (задел)
- ✅ Swagger документация

### 🏗️ Технологии

| Компонент | Технология |
|-----------|------------|
| **Backend** | FastAPI 0.109.0 |
| **ORM** | SQLAlchemy 2.0 (async) |
| **База данных** | PostgreSQL 15 |
| **Брокер очередей** | Redis 7 |
| **Асинхронные задачи** | Celery 5.3 |
| **Контейнеризация** | Docker + Docker Compose |
| **CI/CD** | GitHub Actions |
| **Линтеры** | flake8, black, isort |

---

## 🚀 Быстрый старт

### Требования

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+ (для локальной разработки)

### Запуск через Docker

```bash
# 1. Клонировать репозиторий
git clone https://github.com/Invis874/tender-tracker.git
cd tender-tracker

# 2. Создать .env из примера
cp .env.example .env

# 3. Запустить все сервисы
docker-compose up -d

# 4. Проверить работу
curl http://localhost:8000/health
```

### Сервисы будут доступны

| Сервис | URL |
|--------|-----|
| API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/api/docs |
| ReDoc | http://localhost:8000/api/redoc |
| Adminer | http://localhost:8080 (опционально) |

### Локальная разработка

```bash
# 1. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. Установить зависимости
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 3. Запустить с hot-reload
uvicorn app.main:app --reload
```

## 📊 API Эндпоинты

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | /api/v1/tenders/ | Создать тендер |
| GET | /api/v1/tenders/ | Получить список тендеров |
| GET | /api/v1/tenders/{id} | Получить тендер по ID |
| PUT | /api/v1/tenders/{id}/status | Обновить статус |
| GET | /api/v1/tenders/{id}/history | Получить историю |
| DELETE | /api/v1/tenders/{id} | Удалить тендер |

### Статусы тендера

| Статус | Описание | Допустимые переходы |
|--------|----------|---------------------|
| Черновик | Начальный статус | → Активен, Проигран |
| Активен | Тендер опубликован | → Выигран, Проигран |
| Выигран | Финальный статус | ❌ Запрещены изменения |
| Проигран | Финальный статус | ❌ Запрещены изменения |

### Примеры запросов

#### Создать тендер
```
curl -X POST http://localhost:8000/api/v1/tenders/
-H "Content-Type: application/json"
-d '{
"title": "Закупка оборудования",
"description": "Нужно 10 ноутбуков",
"budget": 1500000,
"created_by": "Иванов Иван"
}'
```

#### Обновить статус
```
curl -X PUT http://localhost:8000/api/v1/tenders/{id}/status
-H "Content-Type: application/json"
-d '{
"new_status": "Активен",
"changed_by": "Петров Петр",
"reason": "Тендер опубликован"
}'
```

#### Получить историю
```
curl http://localhost:8000/api/v1/tenders/{id}/history
```

---

## 🐳 Docker структура

Проект поднимает 4 контейнера:

- **db** - PostgreSQL 15
- **redis** - Redis 7 (брокер)
- **app** - FastAPI приложение
- **celery_worker** - Celery worker
- **adminer** - Управление БД (опционально)

### Переменные окружения
Все настройки управляются через `.env` файл
---

## 🔄 Асинхронные задачи (Celery)

При изменении статуса тендера автоматически запускаются фоновые задачи:

| Задача | Описание | Статус |
|--------|----------|--------|
| Уведомление | Отправка email/Telegram о смене статуса | Заглушка |
| Генерация отчета | Создание PDF отчета по тендеру | Заглушка |
| Логирование | Запись в Elasticsearch/Prometheus | Заглушка |

---

## 🚀 CI/CD (GitHub Actions)

### Continuous Integration

Запускается при каждом push и pull request:

- flake8 - проверка стиля кода
- black - проверка форматирования
- isort - проверка сортировки импортов
- Тесты - запуск тестов с PostgreSQL

### Continuous Deployment

Запускается при push в ветку main:

- Сборка Docker образа
- Публикация в GitHub Container Registry
- Автоматический деплой на сервер

---

## 📝 Лицензия

MIT License © 2026

---

## ✨ Автор

**Макар**
- GitHub: [@Invis874](https://github.com/Invis874)
- Email: akulenko_874@mail.ru