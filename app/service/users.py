from fastapi import HTTPException
from sqlalchemy.ext.asyncio.session import AsyncSession


from app.models import User
from app.repository import users as users_repository


async def create_user(db: AsyncSession, login: str):
    user_id = await users_repository.create_user(db, login)
    if user_id is None:
        raise HTTPException(
            status_code=400,
            detail=f"Login '{login}' already exists"
        )
    
    return {
        "message": f"User '{login}' created",
        "login": login,
        "id": user_id
    }


async def delete_user(db: AsyncSession, login: str):
    deleted_id = await users_repository.delete_user(db, login)
    if deleted_id is None:
        raise HTTPException(
            status_code=404,
            detail=f"Login '{login}' not found"
        )
    
    return {
        "message": f"User '{login}' deleted",
        "login": login,
        "id": deleted_id
    }