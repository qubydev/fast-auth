from sqlalchemy import select

from fast_auth.adapters.base import BaseAuthAdapter
from fast_auth.exceptions import InvalidCredentials, UserAlreadyExists
from fast_auth.security.password import hash_password, verify_password
from fast_auth.security.tokens import create_access_token


class SQLAlchemyAuthAdapter(BaseAuthAdapter):
    def __init__(self, session_factory, user_model) -> None:
        self.session_factory = session_factory
        self.user_model = user_model

    async def create_user(self, data):
        existing_user = await self.get_user_by_email(str(data.email))
        if existing_user is not None:
            raise UserAlreadyExists()

        user = self.user_model(
            email=str(data.email),
            hashed_password=hash_password(data.password),
        )

        async with self.session_factory() as session:
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user

    async def login_user(self, data, config):
        user = await self.get_user_by_email(str(data.email))
        if user is None:
            raise InvalidCredentials()

        if not verify_password(data.password, user.hashed_password):
            raise InvalidCredentials()

        token = create_access_token(
            subject=str(user.id),
            secret_key=config.secret_key,
            algorithm=config.token_algorithm,
            expires_minutes=config.access_token_expires_minutes,
        )
        return {"access_token": token, "token_type": "bearer"}

    async def get_user_by_id(self, user_id: str):
        async with self.session_factory() as session:
            result = await session.execute(
                select(self.user_model).where(self.user_model.id == user_id)
            )
            return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str):
        async with self.session_factory() as session:
            result = await session.execute(
                select(self.user_model).where(self.user_model.email == email)
            )
            return result.scalar_one_or_none()
