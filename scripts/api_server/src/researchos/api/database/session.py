import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# We use SQLite for the current implementation iteration, mapping easily to PostgreSQL later via postgresql+asyncpg://
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite+aiosqlite:///./researchos.db")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
