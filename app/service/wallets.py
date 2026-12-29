from fastapi import HTTPException
from sqlalchemy.ext.asyncio.session import AsyncSession

from decimal import Decimal

from app.schemas.schemas import CreateWalletRequest, WalletResponse, WalletName
from app.repository import wallets as wallets_repository


async def get_wallet(db: AsyncSession, wallet_name: str | None = None):
    
    if wallet_name is None:
        balance = await wallets_repository.get_all_money(db)
        return {"total_balance": balance}
    
    balance = await wallets_repository.get_wallet_balance_by_name(db, wallet_name)
    if balance is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{wallet_name}' not found"
        )
    else:
        return {"wallet": wallet_name, "balance": balance}


async def get_all_wallets(db: AsyncSession):

    wallets = await wallets_repository.get_all_wallets(db)
    return [
        WalletResponse(name=name, balance=balance)
        for name, balance in wallets
    ]


async def create_wallet(db: AsyncSession, wallet: CreateWalletRequest):
    
    new_balance = await wallets_repository.create_wallet(db, wallet.wallet_name, wallet.initial_balance)

    if new_balance is None:
        raise HTTPException(
            status_code=409,
            detail=f"Wallet '{wallet.wallet_name}' already exists"
        )
    else:
        return {
            "message": f"Wallet '{wallet.wallet_name}' created",
            "wallet": wallet.wallet_name,
            "balance": new_balance
        }


async def delete_empty_wallet(db: AsyncSession, wallet_name: WalletName):

    balance = await wallets_repository.delete_empty_wallet(db, wallet_name)

    if balance is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{wallet_name}' not found"
        )
    elif balance != Decimal(0):
        raise HTTPException(
            status_code=409,
            detail=f"Wallet '{wallet_name}' is not empty: balance = {balance}"
        )
    else:
        return {
            "message": f"Wallet '{wallet_name}' deleted",
            "wallet": wallet_name,
            "balance": balance
        }
