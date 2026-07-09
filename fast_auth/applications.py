import inspect
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI

from .adapters.sqlalchemy import SQLAlchemyAuthAdapter
from .config import EmailAndPasswordConfig, FastAuthConfig
from .database import normalize_database_url
from .dependencies import get_current_user_factory
from .routing import create_auth_router


class FastAuth:
    def __init__(
        self,
        database: str,
        secret_key: str | None = None,
        adapter=None,
        base_path: str = "/auth",
        access_token_expires_minutes: int = 60,
        email_and_password: bool | dict | EmailAndPasswordConfig = True,
        session_cookie_name: str = "fast_auth_session",
        session_cookie_secure: bool = False,
        session_cookie_samesite: str = "lax",
        session_cookie_domain: str | None = None,
        session_cookie_path: str = "/",
    ) -> None:
        self._load_env()
        resolved_secret_key = secret_key or self._get_secret_key_from_env()
        resolved_database = normalize_database_url(database)
        self.config = FastAuthConfig(
            secret_key=resolved_secret_key,
            database_url=resolved_database,
            base_path=base_path,
            access_token_expires_minutes=access_token_expires_minutes,
            session_cookie_name=session_cookie_name,
            session_cookie_secure=session_cookie_secure,
            session_cookie_samesite=session_cookie_samesite,
            session_cookie_domain=session_cookie_domain,
            session_cookie_path=session_cookie_path,
            email_and_password=self._build_email_and_password_config(
                email_and_password
            ),
        )
        self.adapter = adapter or SQLAlchemyAuthAdapter(resolved_database)
        self.router = create_auth_router(self)

    def user(self):
        return Depends(get_current_user_factory(self))

    def mount(self, app: FastAPI) -> None:
        app.include_router(self.router)

    def _build_email_and_password_config(
        self,
        config: bool | dict | EmailAndPasswordConfig,
    ) -> EmailAndPasswordConfig:
        if isinstance(config, EmailAndPasswordConfig):
            return config

        if isinstance(config, bool):
            return EmailAndPasswordConfig(enabled=config)

        return EmailAndPasswordConfig.model_validate(config)

    def _get_secret_key_from_env(self) -> str:
        secret_key = os.getenv("FAST_AUTH_SECRET_KEY") or os.getenv("AUTH_SECRET")
        if secret_key:
            return secret_key

        raise RuntimeError(
            "FastAuth secret key is not configured. Set FAST_AUTH_SECRET_KEY "
            "in .env or pass secret_key=... to FastAuth."
        )

    def _load_env(self) -> None:
        for frame in inspect.stack():
            filename = frame.filename
            if f"{os.sep}fast_auth{os.sep}" in filename:
                continue

            env_path = Path(filename).resolve().parent / ".env"
            if env_path.exists():
                load_dotenv(env_path)
                return

        load_dotenv()
