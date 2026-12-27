from sqlalchemy import RowMapping, select, update, exists, func, delete, case
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.models import User


async def create_user(db: AsyncSession, login: str) -> int | None:
    "success - returns id, failure - returns None"
    stmt = insert(User).values(login=login).on_conflict_do_nothing().returning(User.id)
    result = (await db.execute(stmt)).scalar_one_or_none()
    await db.commit()
    return result


async def delete_user(db: AsyncSession, login: str) -> int | None:
    stmt = delete(User).where(User.login == login).returning(User.id)
    result = (await db.execute(stmt)).scalar_one_or_none()
    await db.commit()
    return result