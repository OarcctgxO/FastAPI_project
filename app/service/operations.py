from fastapi import HTTPException

from app.schemas import OperationRequest, TransferRequest
from app.repository import wallets as wallets_repository


async def add_income(operation: OperationRequest):
    
    new_balance = await wallets_repository.add_income(operation.wallet_name, operation.amount)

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


async def add_expense(operation: OperationRequest):
    
    result = await wallets_repository.add_expense(operation.wallet_name, operation.amount)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"Wallet '{operation.wallet_name}' not found"
        )
    
    elif result["new_balance"] is None:
        raise HTTPException(
            status_code=400,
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


async def add_transfer(transfer: TransferRequest):
    pass