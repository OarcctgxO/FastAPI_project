#from sqlalchemy import create_engine, URL, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from collections.abc import AsyncIterator

from app.config import settings


engine = create_async_engine(
    url=settings.DATABASE_URL_asyncpg,
    echo=False,
    #pool_size=5,
    #max_overflow=10
)

SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
#async with SessionLocal() as session:


class Base(DeclarativeBase):
    pass