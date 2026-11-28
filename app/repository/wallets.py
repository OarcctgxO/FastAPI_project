from decimal import Decimal

from app.database import SessionLocal
from app.models import Wallet


def is_wallet_exist(wallet_name: str) -> bool:
    db = SessionLocal()
    try:
        return db.query(Wallet).filter(Wallet.name == wallet_name).first() is not None
    finally:
        db.close()


def add_income(wallet_name: str, amount: Decimal) -> Decimal:
    BALANCE[wallet_name] += amount
    return BALANCE[wallet_name]


def get_wallet_balance_by_name(wallet_name: str) -> Decimal:
    return BALANCE[wallet_name]


def add_expense(wallet_name: str, amount: Decimal) -> Decimal:
    BALANCE[wallet_name] -= amount
    return BALANCE[wallet_name]


def get_all_wallets() -> dict[str, Decimal]:
    return BALANCE.copy()


def create_wallet(wallet_name: str, initial_balance: Decimal) -> Decimal:
    BALANCE[wallet_name] = initial_balance
    return BALANCE[wallet_name]