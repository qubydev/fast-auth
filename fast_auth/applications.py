from fastapi import FastAPI

from .config import AuthConfig
from .routing import create_auth_router


class FastAuth:
    def __init__(self, config: AuthConfig | None = None) -> None:
        self.config = config or AuthConfig()
        self.router = create_auth_router(self.config)

    def mount(self, app: FastAPI) -> None:
        app.include_router(self.router, prefix=self.config.route_prefix)
