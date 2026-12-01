from fastapi import APIRouter

from app.schemas import CreateWalletRequest
from app.service import wallets as wallets_service


router = APIRouter()


@router.get("/balance")
async def get_balance(wallet_name: str | None = None):
    return await wallets_service.get_wallet(wallet_name)


@router.post("/wallets")
async def create_wallet(wallet: CreateWalletRequest):
    return await wallets_service.create_wallet(wallet)