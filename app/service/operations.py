from fastapi import HTTPException
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.schemas.schemas import OperationRequest, TransferRequest
from app.repository import wallets as wallets_repository


async def add_income(db: AsyncSession, operation: OperationRequest):
    
    new_balance = await wallets_repository.add_income(db, operation.wallet_name, operation.amount)

    if new_balance is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{operation.wallet_name}' not found"
        )
    
    return {
        "message": "Income added",
        "wallet": operation.wallet_name,
        "amount": operation.amount,
        "description": operation.description,
        "new_balance": new_balance
    }


async def add_expense(db: AsyncSession, operation: OperationRequest):
    
    result = await wallets_repository.add_expense(db, operation.wallet_name, operation.amount)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{operation.wallet_name}' not found"
        )
    
    elif result["new_balance"] is None:
        raise HTTPException(
            status_code=409,
            detail=f"Insufficient funds. Available: {result["available"]}"
        )
    
    else:
        return {
            "message": "Expense added",
            "wallet": operation.wallet_name,
            "amount": operation.amount,
            "description": operation.description,
            "new_balance": result["new_balance"]
        }


async def add_transfer(db: AsyncSession, tr: TransferRequest):

    result = await wallets_repository.transfer(db, tr.initial_wallet, tr.destination_wallet, tr.transfer_amount)

    success, b1, b2 = result

    if not success:
        if b1 is None and b2 is None:
            raise HTTPException(
                status_code=404,
                detail=f"Wallets '{tr.initial_wallet}' and '{tr.destination_wallet}' not found"
            )
        elif None in result:
            bad_name = tr.initial_wallet if b1 is None else tr.destination_wallet
            raise HTTPException(
                status_code=404,
                detail=f"Wallet '{bad_name}' not found"
            )
        else:
            raise HTTPException(
                status_code=409,
                detail=f"Insufficient funds. Available: {b1}"
            )

    return {
        "message": "Transfer added",
        "amount": tr.transfer_amount,
        "initial_wallet": {
            "wallet": tr.initial_wallet,
            "new_balance": b1
        },
        "destination_wallet": {
            "wallet": tr.destination_wallet,
            "new_balance": b2
        },
        "description": tr.description,
    }
