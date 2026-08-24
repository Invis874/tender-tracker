from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import engine, Base
from app.routers import tenders
from app.utils.logger import setup_logging

# Настройка логирования
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Startup
    logger.info("Запуск приложения...")
    async with engine.begin() as conn:
        # Создание таблиц (для разработки)
        # В продакшене использовать Alembic миграции
        await conn.run_sync(Base.metadata.create_all)
    logger.info("База данных инициализирована")
    
    yield
    
    # Shutdown
    logger.info("Завершение работы приложения...")
    await engine.dispose()
    logger.info("Соединения с БД закрыты")

# Создаем приложение
app = FastAPI(
    title="Tender Tracker API",
    version="1.0.0",
    description="Микросервис для трекинга статусов тендеров",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Регистрация роутеров
app.include_router(tenders.router)

# Health check
@app.get("/health", tags=["health"])
async def health_check():
    """Проверка работоспособности сервиса"""
    return {
        "status": "ok",
        "service": "tender-tracker",
        "version": "1.0.0"
    }

# Глобальный обработчик ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Необработанная ошибка: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Внутренняя ошибка сервера",
            "error": str(exc) if settings.DEBUG else None
        }
    )

# Для запуска через uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )