from pydantic import BaseModel, Field, field_validator, StringConstraints

from decimal import Decimal
from typing import Annotated


WalletName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=127),
]


class OperationRequest(BaseModel):
    wallet_name: WalletName
    amount: Decimal
    description: str | None = Field(None, max_length=255)
    
    @field_validator('amount')
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        
        if v <= 0:
            raise ValueError("Amount must be positive")
        
        return v


class CreateWalletRequest(BaseModel):
    wallet_name: WalletName
    initial_balance: Decimal = Decimal(0)
    
    @field_validator('initial_balance')
    def balance_not_negative(cls, v: Decimal) -> Decimal:
        
        if v < 0:
            raise ValueError("Initial balance cannot be negative")
        
        return v


class TransferRequest(BaseModel):
    initial_wallet: WalletName
    destination_wallet: WalletName
    transfer_amount: Decimal
    description: str | None = Field(None, max_length=255)
    
    @field_validator('transfer_amount')
    def is_transfer_positive(cls, v: Decimal) -> Decimal:
        
        if v <= 0:
            raise ValueError("Transfer balance must be positive value")
        
        return v


class WalletResponse(BaseModel):
    name: str
    balance: Decimal


UserLogin = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=127),
]


UserPassword = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=127),
]


class UserRegisterRequest(BaseModel):
    login: UserLogin
    password: UserPassword


class UserRegisterResponse(BaseModel):
    login: UserLogin
    user_id: int


class UserAuthRequest(UserRegisterRequest):
    pass


class UserAuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
