from fastapi import APIRouter

from app.schemas import CreateWalletRequest
from app.service import wallets as wallets_service


router = APIRouter()


@router.get("/balance")
async def get_balance(wallet_name: str | None = None):
    return await wallets_service.get_wallet(wallet_name)


@router.get("/wallets")
async def get_wallets():
    return await wallets_service.get_all_wallets()


@router.post("/wallets")
async def create_wallet(wallet: CreateWalletRequest):
    return await wallets_service.create_wallet(wallet)


@router.delete("/wallets/{wallet}")
async def delete_empty_wallet(wallet_name: str):
    await wallets_service.delete_empty_wallet(wallet_name)