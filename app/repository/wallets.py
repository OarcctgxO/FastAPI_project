from sqlalchemy import RowMapping, select, update, exists, func, delete, case
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio.session import AsyncSession

from decimal import Decimal

from app.models import Wallet


async def is_wallet_exist(db: AsyncSession, wallet_name: str) -> bool:

    query = select(exists().where(Wallet.name == wallet_name))
    result = await db.execute(query)
    return result.scalar_one()


async def add_income(db: AsyncSession, wallet_name: str, amount: Decimal) -> Decimal | None:

    stmt = update(
        Wallet).where(
            Wallet.name == wallet_name).values(
                balance=Wallet.balance+amount).returning(
                    Wallet.balance)

    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one_or_none()
        


async def get_wallet_balance_by_name(db: AsyncSession, wallet_name: str) -> Decimal | None:

    query = select(Wallet.balance).where(Wallet.name == wallet_name)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_all_wallets(db: AsyncSession) -> list[tuple[str, Decimal]]:

    query = select(Wallet.name, Wallet.balance)
    result = await db.execute(query)
    return [(name, balance) for name, balance in result.all()]


async def add_expense(db: AsyncSession, wallet_name: str, amount: Decimal) -> RowMapping | None:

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

    result = (await db.execute(stmt)).mappings().one_or_none()
    await db.commit()
    return result


async def transfer(
    db: AsyncSession,
    initial_wallet: str, destination_wallet: str, transfer_amount: Decimal
) -> tuple[bool, Decimal | None, Decimal | None]:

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
        .returning(Wallet.balance)
        .cte("expense")
    )

    income = (
        update(Wallet)
        .where(
            Wallet.name == destination_wallet,
            select(expense.c.balance).exists(),
        )
        .values(balance=Wallet.balance + transfer_amount)
        .returning(Wallet.balance)
        .cte("income")
    )

    success = select(income.c.balance).exists()
    initial_balance = (
        select(Wallet.balance)
        .where(Wallet.name == initial_wallet)
        .scalar_subquery()
    )
    destination_balance = (
        select(Wallet.balance)
        .where(Wallet.name == destination_wallet)
        .scalar_subquery()
    )

    stmt = select(
        success,
        case(
            (success, select(expense.c.balance).scalar_subquery()),
            else_=initial_balance,
        ),
        case(
            (success, select(income.c.balance).scalar_subquery()),
            else_=destination_balance,
        ),
    )

    transferred, sender_balance, recipient_balance = (await db.execute(stmt)).one()
    if transferred:
        await db.commit()
    else:
        await db.rollback()
    return transferred, sender_balance, recipient_balance


async def get_all_money(db: AsyncSession) -> Decimal | None:

    query = select(func.sum(Wallet.balance))
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def create_wallet(db: AsyncSession, wallet_name: str, initial_balance: Decimal) -> Decimal | None:

    stmt = insert(
        Wallet).values(
            name=wallet_name,balance=initial_balance).on_conflict_do_nothing(
            ).returning(
                Wallet.balance)

    result = (await db.execute(stmt)).scalar_one_or_none()
    await db.commit()
    return result


async def delete_empty_wallet(db: AsyncSession, wallet_name: str) -> Decimal | None:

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

    result = (await db.execute(stmt)).scalar_one_or_none()
    await db.commit()
    return result