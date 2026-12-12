from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.config import settings


engine = create_async_engine(
    url=settings.DATABASE_URL_asyncpg,
    echo=False,
    #pool_size=5,
    #max_overflow=10
)

SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass