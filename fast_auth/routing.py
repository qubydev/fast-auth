from fastapi import APIRouter

from .schemas import LoginInput, SignupInput, TokenOutput, UserOutput


def create_auth_router(auth) -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["auth"])

    @router.post("/signup", response_model=UserOutput)
    async def signup(data: SignupInput):
        return await auth.adapter.create_user(data)

    @router.post("/login", response_model=TokenOutput)
    async def login(data: LoginInput):
        return await auth.adapter.login_user(data, auth.config)

    @router.get("/me", response_model=UserOutput)
    async def me(user=auth.user()):
        return user

    return router
