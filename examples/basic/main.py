from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from fast_auth import FastAuth
from fast_auth.adapters.sqlalchemy import SQLAlchemyAuthAdapter
from fast_auth.models.sqlalchemy import FastAuthUserMixin

DATABASE_URL = "sqlite+aiosqlite:///./app.db"

engine = create_async_engine(DATABASE_URL)
session_factory = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(FastAuthUserMixin, Base):
    __tablename__ = "users"


adapter = SQLAlchemyAuthAdapter(
    session_factory=session_factory,
    user_model=User,
)

auth = FastAuth(
    secret_key="change-this-secret-for-local-development",
    adapter=adapter,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(auth.router)


@app.get("/")
async def root():
    return {"message": "fast-auth basic example"}


@app.get("/protected")
async def protected(user=auth.user()):
    return {"id": user.id, "email": user.email}
