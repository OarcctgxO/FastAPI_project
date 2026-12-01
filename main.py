from fastapi import FastAPI

from contextlib import asynccontextmanager

from app.api.v1.wallets import router as wallet_router
from app.api.v1.operations import router as operations_router
import app.models  # Регистрирует Wallet и CommonHistory в Base.metadata
from app.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(wallet_router, prefix="/api/v1", tags=["wallet"])
app.include_router(operations_router, prefix="/api/v1", tags=["operations"])
