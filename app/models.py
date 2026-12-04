from sqlalchemy import Numeric, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from decimal import Decimal
from datetime import datetime

from app.database import Base


class Wallet(Base):
    __tablename__ = "wallet"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(18, 2))


class CommonHistory(Base):
    __tablename__ = "history"

    id: Mapped[int] = mapped_column(primary_key=True)
    operation_type: Mapped[str]
    wallet_name: Mapped[str] = mapped_column(unique=True)
    balance_change: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    description: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )