from fastapi import Depends, FastAPI

from .config import FastAuthConfig
from .dependencies import get_current_user_factory
from .routing import create_auth_router


class FastAuth:
    def __init__(
        self,
        secret_key: str,
        adapter,
        access_token_expires_minutes: int = 60,
    ) -> None:
        self.config = FastAuthConfig(
            secret_key=secret_key,
            access_token_expires_minutes=access_token_expires_minutes,
        )
        self.adapter = adapter
        self.router = create_auth_router(self)

    def user(self):
        return Depends(get_current_user_factory(self))

    def mount(self, app: FastAPI) -> None:
        app.include_router(self.router)
