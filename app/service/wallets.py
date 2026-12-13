from fastapi import HTTPException

from decimal import Decimal

from app.schemas import CreateWalletRequest, WalletResponse
from app.repository import wallets as wallets_repository


async def get_wallet(wallet_name: str | None = None):
    
    if wallet_name is None:
        balance = await wallets_repository.get_all_money()
        return {"total_balance": balance}
    
    balance = await wallets_repository.get_wallet_balance_by_name(wallet_name)
    if balance is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{wallet_name}' not found"
        )
    else:
        return {"wallet": wallet_name, "balance": balance}


async def get_all_wallets():

    wallets = await wallets_repository.get_all_wallets()
    return [
        WalletResponse(name=name, balance=balance)
        for name, balance in wallets
    ]


async def create_wallet(wallet: CreateWalletRequest):
    
    new_balance = await wallets_repository.create_wallet(wallet.name, wallet.initial_balance)

    if new_balance is None:
        raise HTTPException(
            status_code=400,
            detail=f"Wallet '{wallet.name}' already exists"
        )
    else:
        return {
            "message": f"Wallet '{wallet.name}' created",
            "wallet": wallet.name,
            "balance": new_balance
        }


async def delete_empty_wallet(wallet_name: str):

    balance = await wallets_repository.delete_empty_wallet(wallet_name)

    if balance is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{wallet_name}' not found"
        )
    elif balance != Decimal(0):
        raise HTTPException(
            status_code=400,
            detail=f"Wallet '{wallet_name}' is not empty: balance = {balance}"
        )
    else:
        return {
            "message": f"Wallet '{wallet_name}' deleted",
            "wallet": wallet_name,
            "balance": balance
        }