from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.schemas.schemas import UserLogin, UserPassword, UserRegisterRequest, UserRegisterResponse, UserAuthRequest, UserAuthResponse
from app.service import users as users_service
from app.dependencies import get_current_user, get_db


router = APIRouter()


@router.post("/users", response_model=UserRegisterResponse, status_code=201)
async def create_user(payload: UserRegisterRequest, db: AsyncSession = Depends(get_db)):
    return await users_service.create_user(db, payload.login, payload.password)


@router.post("/auth/login", response_model=UserAuthResponse)
async def login(payload: UserAuthRequest, db: AsyncSession = Depends(get_db)):
    return await users_service.authenticate_user(db, payload.login, payload.password)


@router.delete("/users/{login}", dependencies=[Depends(get_current_user)])
async def delete_user(login: UserLogin, db: AsyncSession = Depends(get_db)):
    return await users_service.delete_user(db, login)
