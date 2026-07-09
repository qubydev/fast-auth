import logging
import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, insert, inspect, select
from sqlalchemy.exc import IntegrityError, NoSuchModuleError, OperationalError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from fast_auth import db
from fast_auth.database import database_install_hint
from fast_auth.exceptions import DatabaseNotSetup, InvalidCredentials, UserAlreadyExists
from fast_auth.security.password import hash_password, verify_password

logger = logging.getLogger("fast_auth")


@dataclass
class AuthUser:
    id: str
    name: str
    email: str
    email_verified: bool
    image: str | None
    created_at: datetime
    updated_at: datetime


class SQLAlchemyAuthAdapter:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url
        try:
            self.engine = create_async_engine(database_url)
        except (ImportError, ModuleNotFoundError, NoSuchModuleError) as exc:
            hint = database_install_hint(database_url)
            message = f"FastAuth could not load the database driver for {database_url}."
            if hint is not None:
                message = f"{message} {hint}"
            raise RuntimeError(message) from exc

        self.session_factory = async_sessionmaker(self.engine, expire_on_commit=False)

    async def setup_database(self, force: bool = False) -> list[str]:
        async with self.engine.begin() as connection:
            existing_tables = await connection.run_sync(
                lambda sync_connection: set(inspect(sync_connection).get_table_names())
            )
            conflicts = sorted(existing_tables.intersection(db.table_names))
            if conflicts:
                if not force:
                    table_list = ", ".join(conflicts)
                    raise RuntimeError(
                        f"FastAuth table(s) already exist: {table_list}. "
                        "Delete them first, or run setup with --force."
                    )

                await connection.run_sync(db.metadata.drop_all)

            await connection.run_sync(db.metadata.create_all)

        return db.table_names

    async def create_user(self, data):
        email = str(data.email).strip().lower()
        name = data.name.strip()
        existing_user = await self.get_user_by_email(email)
        if existing_user is not None:
            raise UserAlreadyExists()

        user_id = str(uuid.uuid4())
        account_id = str(uuid.uuid4())
        try:
            async with self.session_factory() as session:
                await session.execute(
                    insert(db.user).values(
                        id=user_id,
                        name=name,
                        email=email,
                        email_verified=False,
                    )
                )
                await session.execute(
                    insert(db.account).values(
                        id=account_id,
                        user_id=user_id,
                        provider_id="credential",
                        account_id=user_id,
                        password=hash_password(data.password),
                    )
                )
                await session.commit()
        except IntegrityError as exc:
            raise UserAlreadyExists() from exc
        except OperationalError as exc:
            raise self._database_error(exc) from exc

        return await self.get_user_by_id(user_id)

    async def login_user(self, data, config):
        user = await self.get_user_by_email(str(data.email).strip().lower())
        if user is None:
            await self._hash_for_timing(data.password)
            raise InvalidCredentials()

        password = await self.get_credential_password(user.id)
        if password is None:
            await self._hash_for_timing(data.password)
            raise InvalidCredentials()

        if not verify_password(data.password, password):
            raise InvalidCredentials()

        token = await self.create_session(
            user_id=user.id,
            expires_minutes=config.access_token_expires_minutes,
        )
        return {"access_token": token, "token_type": "bearer", "user": user}

    async def create_session(self, user_id: str, expires_minutes: int) -> str:
        token = secrets.token_urlsafe(32)
        session_id = str(uuid.uuid4())
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        try:
            async with self.session_factory() as session:
                await session.execute(
                    insert(db.session).values(
                        id=session_id,
                        user_id=user_id,
                        token=token,
                        expires_at=expires_at,
                    )
                )
                await session.commit()
        except OperationalError as exc:
            raise self._database_error(exc) from exc

        return token

    async def get_user_by_session_token(self, token: str):
        try:
            async with self.session_factory() as session:
                result = await session.execute(
                    select(db.user)
                    .join(db.session, db.session.c.user_id == db.user.c.id)
                    .where(db.session.c.token == token)
                    .where(db.session.c.expires_at > datetime.now(timezone.utc))
                )
                row = result.mappings().one_or_none()
                return self._build_user(row)
        except OperationalError as exc:
            raise self._database_error(exc) from exc

    async def delete_session(self, token: str) -> None:
        try:
            async with self.session_factory() as session:
                await session.execute(
                    delete(db.session).where(db.session.c.token == token)
                )
                await session.commit()
        except OperationalError as exc:
            raise self._database_error(exc) from exc

    async def get_credential_password(self, user_id: str) -> str | None:
        try:
            async with self.session_factory() as session:
                result = await session.execute(
                    select(db.account.c.password)
                    .where(db.account.c.user_id == user_id)
                    .where(db.account.c.provider_id == "credential")
                )
                return result.scalar_one_or_none()
        except OperationalError as exc:
            raise self._database_error(exc) from exc

    async def get_user_by_id(self, user_id: str):
        try:
            async with self.session_factory() as session:
                result = await session.execute(
                    select(db.user).where(db.user.c.id == user_id)
                )
                row = result.mappings().one_or_none()
                return self._build_user(row)
        except OperationalError as exc:
            raise self._database_error(exc) from exc

    async def get_user_by_email(self, email: str):
        try:
            async with self.session_factory() as session:
                result = await session.execute(
                    select(db.user).where(db.user.c.email == email.lower())
                )
                row = result.mappings().one_or_none()
                return self._build_user(row)
        except OperationalError as exc:
            raise self._database_error(exc) from exc

    def _build_user(self, row) -> AuthUser | None:
        if row is None:
            return None

        return AuthUser(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            email_verified=row["email_verified"],
            image=row["image"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    async def _hash_for_timing(self, password: str) -> None:
        hash_password(password)

    def _database_error(self, exc: OperationalError) -> DatabaseNotSetup:
        if "no such table" in str(exc).lower():
            logger.error(
                "FastAuth database tables are missing for %s. "
                "Run `fast-auth setup` from the same project root as your app, "
                "or verify the configured database URL.",
                self.database_url,
            )
            return DatabaseNotSetup()

        raise exc
