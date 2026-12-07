from fastapi import APIRouter

from app.schemas import OperationRequest, TransferRequest
from app.service import operations as operations_service


router = APIRouter()


@router.post("/operations/income")
async def add_income(operation: OperationRequest):
    return await operations_service.add_income(operation)


@router.post("/operations/expense")
async def add_expense(operation: OperationRequest):
    return await operations_service.add_expense(operation)


@router.post("/operations/transfer")
async def add_transfer(operation: TransferRequest):
    return await operations_service.add_transfer(operation)