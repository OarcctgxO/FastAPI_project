from fastapi import HTTPException
from sqlalchemy.ext.asyncio.session import AsyncSession


from app.security import create_access_token, create_refresh_token, get_password_hash, verify_password
from app.repository import users as users_repository


async def create_user(db: AsyncSession, login: str, password: str):
    password_hash = get_password_hash(password)
    user_id = await users_repository.create_user(db, login, password_hash)
    if user_id is None:
        raise HTTPException(
            status_code=409,
            detail=f"Login '{login}' already exists"
        )
    
    return {
        "message": f"User '{login}' created",
        "login": login,
        "user_id": user_id
    }


async def authenticate_user(db: AsyncSession, login: str, password: str):
    user = await users_repository.get_user_by_login(db, login)

    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Incorrect login or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = {"sub": str(user.id)}
    return {
        "access_token": create_access_token(token_data),
        "refresh_token": create_refresh_token(token_data),
        "token_type": "bearer",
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
