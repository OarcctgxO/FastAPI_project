from sqlalchemy import select, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.models import User


async def create_user(db: AsyncSession, login: str, password_hash: str) -> int | None:
    "success - returns id, failure - returns None"
    stmt = (
        insert(User)
        .values(login=login, password_hash=password_hash)
        .on_conflict_do_nothing()
        .returning(User.id)
    )
    result = (await db.execute(stmt)).scalar_one_or_none()
    await db.commit()
    return result


async def get_user_by_login(db: AsyncSession, login: str) -> User | None:
    stmt = select(User).where(User.login == login)
    return (await db.execute(stmt)).scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id)
    return (await db.execute(stmt)).scalar_one_or_none()


async def delete_user(db: AsyncSession, login: str) -> int | None:
    stmt = delete(User).where(User.login == login).returning(User.id)
    result = (await db.execute(stmt)).scalar_one_or_none()
    await db.commit()
    return result
