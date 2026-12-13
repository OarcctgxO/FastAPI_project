from sqlalchemy import RowMapping, select, update, exists, func, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import aliased

from decimal import Decimal

from app.database import SessionLocal
from app.models import Wallet


async def is_wallet_exist(wallet_name: str) -> bool:

    query = select(exists().where(Wallet.name == wallet_name))
    async with SessionLocal() as session:
        result = await session.execute(query)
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

    query = select(Wallet.balance).where(Wallet.name == wallet_name)
    async with SessionLocal() as session:
        result = await session.execute(query)
        return result.scalar_one_or_none()


async def get_all_wallets() -> list[tuple[str, Decimal]]:

    query = select(Wallet.name, Wallet.balance)
    async with SessionLocal() as session:
        result = await session.execute(query)
        return [(name, balance) for name, balance in result.all()]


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


async def transfer(
    initial_wallet: str, destination_wallet: str, transfer_amount: Decimal
) -> Decimal | None:

    recipient = aliased(Wallet)
    recipient_exists = (
        select(recipient.id).where(recipient.name == destination_wallet).exists()
    )

    expense = (
        update(Wallet)
        .where(
            Wallet.name == initial_wallet,
            Wallet.name != destination_wallet,
            Wallet.balance >= transfer_amount,
            recipient_exists,
        )
        .values(balance=Wallet.balance - transfer_amount)
        .returning(Wallet.id)
        .cte("expense")
    )

    stmt = (
        update(Wallet)
        .where(
            Wallet.name == destination_wallet,
            select(expense.c.id).exists(),
        )
        .values(balance=Wallet.balance + transfer_amount)
        .returning(Wallet.balance)
    )

    async with SessionLocal() as session:
        new_balance = (await session.execute(stmt)).scalar_one_or_none()
        if new_balance is None:
            await session.rollback()
        else:
            await session.commit()
        return new_balance


async def get_all_money() -> Decimal | None:

    query = select(func.sum(Wallet.balance))
    async with SessionLocal() as session:
        result = await session.execute(query)
        return result.scalar_one_or_none()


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


async def delete_empty_wallet(wallet_name: str) -> Decimal | None:

    zero = Decimal("0")

    matched = (
        select(Wallet.id, Wallet.balance)
        .where(Wallet.name == wallet_name)
        .with_for_update()
        .cte("matched")
    )

    deleted = (
        delete(Wallet)
        .where(Wallet.id == matched.c.id, matched.c.balance == zero)
        .returning(Wallet.balance)
        .cte("deleted")
    )

    stmt = (
        select(matched.c.balance)
        .where(matched.c.balance.is_distinct_from(zero))
        .union_all(select(deleted.c.balance))
    )

    async with SessionLocal() as session:
        result = (await session.execute(stmt)).scalar_one_or_none()
        await session.commit()
        return result