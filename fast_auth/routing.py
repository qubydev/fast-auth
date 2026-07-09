from fastapi import APIRouter

from .config import AuthConfig
from .schemas import HealthResponse


def create_auth_router(config: AuthConfig) -> APIRouter:
    router = APIRouter(tags=[config.route_tag])

    @router.get("/health", response_model=HealthResponse)
    async def auth_health() -> HealthResponse:
        return HealthResponse(status="ok")

    return router
