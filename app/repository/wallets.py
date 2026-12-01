from sqlalchemy import select, update, exists, insert, func

from decimal import Decimal

from app.database import SessionLocal
from app.models import Wallet


async def is_wallet_exist(wallet_name: str) -> bool:
    stmt = select(exists().where(Wallet.name == wallet_name))
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        return result.scalar_one()


async def add_income(wallet_name: str, amount: Decimal) -> Decimal:
    stmt = update(
        Wallet).where(
            Wallet.name == wallet_name).values(
                balance=Wallet.balance+amount).returning(
                    Wallet.balance)
    async with SessionLocal() as session:
        result = (await session.execute(stmt)).scalar_one()
        await session.commit()
        return result


async def get_wallet_balance_by_name(wallet_name: str) -> Decimal:
    stmt = select(Wallet.balance).where(Wallet.name == wallet_name)
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        return result.scalar_one()


async def add_expense(wallet_name: str, amount: Decimal) -> Decimal:
    stmt = update(
        Wallet).where(
            Wallet.name == wallet_name).values(
                balance=Wallet.balance-amount).returning(
                    Wallet.balance)
    async with SessionLocal() as session:
        result = (await session.execute(stmt)).scalar_one()
        await session.commit()
        return result


async def get_all_money() -> Decimal:
    stmt = select(func.sum(Wallet.balance))
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        return result.scalar_one() or Decimal(0)


async def create_wallet(wallet_name: str, initial_balance: Decimal) -> Decimal:
    stmt = insert(
        Wallet).values(
            name=wallet_name,balance=initial_balance).returning(
                Wallet.balance)
    async with SessionLocal() as session:
        result = (await session.execute(stmt)).scalar_one()
        await session.commit()
        return result
