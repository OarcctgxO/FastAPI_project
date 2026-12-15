from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.schemas import CreateWalletRequest
from app.service import wallets as wallets_service
from app.dependencies import get_db


router = APIRouter()


@router.get("/balance")
async def get_balance(wallet_name: str | None = None, db: AsyncSession = Depends(get_db)):
    return await wallets_service.get_wallet(db, wallet_name)


@router.get("/wallets")
async def get_wallets(db: AsyncSession = Depends(get_db)):
    return await wallets_service.get_all_wallets(db)


@router.post("/wallets")
async def create_wallet(wallet: CreateWalletRequest, db: AsyncSession = Depends(get_db)):
    return await wallets_service.create_wallet(db, wallet)


@router.delete("/wallets/{wallet}")
async def delete_empty_wallet(wallet_name: str, db: AsyncSession = Depends(get_db)):
    await wallets_service.delete_empty_wallet(db, wallet_name)