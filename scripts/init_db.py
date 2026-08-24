import asyncio
import sys
import os

# Добавляем корневую папку в путь
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine

from app.models import Base
from app.config import settings

async def init_database():
    """Инициализация БД - создание таблиц"""
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=True
    )
    
    try:
        async with engine.begin() as conn:
            # Создаем все таблицы
            await conn.run_sync(Base.metadata.create_all)
            
        print("✅ Database initialized")
        
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        raise
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(init_database())