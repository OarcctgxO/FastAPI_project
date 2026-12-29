from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.schemas.schemas import CreateWalletRequest, WalletName
from app.service import wallets as wallets_service
from app.dependencies import get_current_user, get_db


router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/balance")
async def get_balance(wallet_name: WalletName | None = None, db: AsyncSession = Depends(get_db)):
    return await wallets_service.get_wallet(db, wallet_name)


@router.get("/wallets")
async def get_wallets(db: AsyncSession = Depends(get_db)):
    return await wallets_service.get_all_wallets(db)


@router.post("/wallets")
async def create_wallet(wallet: CreateWalletRequest, db: AsyncSession = Depends(get_db)):
    return await wallets_service.create_wallet(db, wallet)


@router.delete("/wallets/{wallet_name}")
async def delete_empty_wallet(wallet_name: WalletName, db: AsyncSession = Depends(get_db)):
    return await wallets_service.delete_empty_wallet(db, wallet_name)
