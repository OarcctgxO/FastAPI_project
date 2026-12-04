from sqlalchemy import RowMapping, select, update, exists, func
from sqlalchemy.dialects.postgresql import insert

from decimal import Decimal

from app.database import SessionLocal
from app.models import Wallet


async def is_wallet_exist(wallet_name: str) -> bool:
    stmt = select(exists().where(Wallet.name == wallet_name))
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        return result.scalar_one()


async def add_income(wallet_name: str, amount: Decimal) -> Decimal | None:
    stmt = update(
        Wallet).where(
            Wallet.name == wallet_name).values(
                balance=Wallet.balance+amount).returning(
                    Wallet.balance)
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        await session.commit()
        return result.scalar_one_or_none()
        


async def get_wallet_balance_by_name(wallet_name: str) -> Decimal | None:
    stmt = select(Wallet.balance).where(Wallet.name == wallet_name)
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def add_expense(wallet_name: str, amount: Decimal) -> RowMapping | None:
    wallet = (
    select(Wallet.id, Wallet.balance)
    .where(Wallet.name == wallet_name)
    .with_for_update()
    .cte("locked_wallet")
    )

    debit = (
        update(Wallet)
        .where(Wallet.id == wallet.c.id, wallet.c.balance >= amount)
        .values(balance=wallet.c.balance - amount)
        .returning(Wallet.id, Wallet.balance.label("new_balance"))
        .cte("debit")
    )

    stmt = (
        select(wallet.c.balance.label("available"), debit.c.new_balance)
        .select_from(wallet.outerjoin(debit, wallet.c.id == debit.c.id))
    )
    async with SessionLocal() as session:
        result = (await session.execute(stmt)).mappings().one_or_none()
        await session.commit()
        return result


async def get_all_money() -> Decimal:
    stmt = select(func.sum(Wallet.balance))
    async with SessionLocal() as session:
        result = await session.execute(stmt)
        return result.scalar_one() or Decimal(0)


async def create_wallet(wallet_name: str, initial_balance: Decimal) -> Decimal | None:
    stmt = insert(
        Wallet).values(
            name=wallet_name,balance=initial_balance).on_conflict_do_nothing(
            index_elements=[Wallet.name]).returning(
                Wallet.balance)
    async with SessionLocal() as session:
        result = (await session.execute(stmt)).scalar_one_or_none()
        await session.commit()
        return result
