import asyncio
import asyncpg
import os
import sys
import time

async def wait_for_db():
    """Ожидание готовности БД"""
    # Берем DATABASE_URL и убираем +asyncpg
    db_url = os.getenv("DATABASE_URL")
    
    if not db_url:
        print("❌ DATABASE_URL не задан")
        sys.exit(1)
    
    # Убираем +asyncpg из DSN для asyncpg
    db_url = db_url.replace("postgresql+asyncpg://", "postgresql://")
    
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        try:
            conn = await asyncpg.connect(db_url)
            await conn.close()
            print("✅ БД готова к работе")
            return True
        except Exception as e:
            attempt += 1
            print(f"⏳ Попытка {attempt}/{max_attempts}: {e}")
            time.sleep(2)
    
    print("❌ Не удалось подключиться к БД")
    sys.exit(1)

if __name__ == "__main__":
    asyncio.run(wait_for_db())