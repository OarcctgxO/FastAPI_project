from typing import AsyncGenerator

from app.database import SessionLocal

from sqlalchemy.ext.asyncio.session import AsyncSession


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as db:
        yield db