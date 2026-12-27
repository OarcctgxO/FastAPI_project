from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.schemas import UserRequest, UserLogin
from app.service import users as users_service
from app.dependencies import get_db


router = APIRouter()


@router.post("/users")
async def create_user(payload: UserRequest, db: AsyncSession = Depends(get_db)):
    return await users_service.create_user(db, payload.login)


@router.delete("/users/{login}")
async def delete_user(login: UserLogin, db: AsyncSession = Depends(get_db)):
    return await users_service.delete_user(db, login)