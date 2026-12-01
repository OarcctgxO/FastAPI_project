from fastapi import HTTPException

from app.schemas import CreateWalletRequest
from app.repository import wallets as wallets_repository


async def get_wallet(wallet_name: str | None = None):
    
    if wallet_name is None:
        balance = await wallets_repository.get_all_money()
        return {"total_balance": balance}
    
    if not await wallets_repository.is_wallet_exist(wallet_name):
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{wallet_name}' not found"
        )
    
    balance = await wallets_repository.get_wallet_balance_by_name(wallet_name)
    return {"wallet": wallet_name, "balance": balance}


async def create_wallet(wallet: CreateWalletRequest):
    
    if await wallets_repository.is_wallet_exist(wallet.name):
        raise HTTPException(
            status_code=400,
            detail=f"Wallet '{wallet.name}' already exists"
        )
    
    new_balance = await wallets_repository.create_wallet(wallet.name, wallet.initial_balance)
    
    return {
        "message": f"Wallet '{wallet.name}' created",
        "wallet": wallet.name,
        "balance": new_balance
    }