"""Async SQLAlchemy setup and database helpers."""
from pathlib import Path
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy import select
from config import settings
from database.models import Base, Product
from catalog import PRODUCTS

url = settings.DATABASE_URL
if url.startswith("sqlite"):
    db_path = url.split("///", 1)[-1]
    if db_path.startswith("/"):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    elif db_path and db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
engine = create_async_engine(url, echo=False)
Session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with Session() as session:
        for item in PRODUCTS:
            if not await session.get(Product, item["id"]):
                session.add(Product(**item))
        await session.commit()
