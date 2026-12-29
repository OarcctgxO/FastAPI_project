from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.schemas.schemas import OperationRequest, TransferRequest
from app.service import operations as operations_service
from app.dependencies import get_current_user, get_db


router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post("/operations/income")
async def add_income(operation: OperationRequest, db: AsyncSession = Depends(get_db)):
    return await operations_service.add_income(db, operation)


@router.post("/operations/expense")
async def add_expense(operation: OperationRequest, db: AsyncSession = Depends(get_db)):
    return await operations_service.add_expense(db, operation)


@router.post("/operations/transfer")
async def add_transfer(operation: TransferRequest, db: AsyncSession = Depends(get_db)):
    return await operations_service.add_transfer(db, operation)
