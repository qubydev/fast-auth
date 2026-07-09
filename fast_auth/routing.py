from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPAuthorizationCredentials

from .dependencies import bearer
from .pages import login_page, signup_page
from .schemas import LoginInput, SignupInput, SuccessOutput, TokenOutput, UserOutput


def create_auth_router(auth) -> APIRouter:
    router = APIRouter(tags=["auth"])
    base_path = auth.config.base_path.rstrip("/")

    @router.get("/login", response_class=HTMLResponse)
    async def login_view() -> HTMLResponse:
        return HTMLResponse(login_page(auth.config))

    @router.get("/signup", response_class=HTMLResponse)
    async def signup_view() -> HTMLResponse:
        return HTMLResponse(signup_page(auth.config))

    if auth.config.email_and_password.enabled:

        @router.get(f"{base_path}/login", response_class=HTMLResponse)
        async def auth_login_view() -> HTMLResponse:
            return HTMLResponse(login_page(auth.config))

        @router.get(f"{base_path}/signup", response_class=HTMLResponse)
        async def auth_signup_view() -> HTMLResponse:
            return HTMLResponse(signup_page(auth.config))

        async def signup_handler(data: SignupInput, response: Response):
            user = await auth.adapter.create_user(data)
            token = await auth.adapter.create_session(
                user_id=user.id,
                expires_minutes=auth.config.access_token_expires_minutes,
            )
            set_session_cookie(auth, response, token)
            return {"access_token": token, "token_type": "bearer", "user": user}

        async def login_handler(data: LoginInput, response: Response):
            result = await auth.adapter.login_user(data, auth.config)
            set_session_cookie(auth, response, result["access_token"])
            return result

        @router.post(f"{base_path}/signup", response_model=TokenOutput)
        async def signup(data: SignupInput, response: Response):
            return await signup_handler(data, response)

        @router.post(f"{base_path}/sign-up/email", response_model=TokenOutput)
        async def sign_up_email(data: SignupInput, response: Response):
            return await signup_handler(data, response)

        @router.post(f"{base_path}/login", response_model=TokenOutput)
        async def login(data: LoginInput, response: Response):
            return await login_handler(data, response)

        @router.post(f"{base_path}/sign-in/email", response_model=TokenOutput)
        async def sign_in_email(data: LoginInput, response: Response):
            return await login_handler(data, response)

    async def sign_out_handler(
        request: Request,
        response: Response,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    ):
        token = request.cookies.get(auth.config.session_cookie_name)
        if token is None and credentials is not None:
            token = credentials.credentials

        if token is not None:
            await auth.adapter.delete_session(token)

        clear_session_cookie(auth, response)
        return {"success": True}

    @router.post(f"{base_path}/sign-out", response_model=SuccessOutput)
    async def sign_out(
        result=Depends(sign_out_handler),
    ):
        return result

    @router.post(f"{base_path}/logout", response_model=SuccessOutput)
    async def logout(
        result=Depends(sign_out_handler),
    ):
        return result

    @router.get(f"{base_path}/me", response_model=UserOutput)
    async def me(user=auth.user()):
        return user

    @router.get(f"{base_path}/session", response_model=UserOutput)
    async def session(user=auth.user()):
        return user

    return router


def set_session_cookie(auth, response: Response, token: str) -> None:
    response.set_cookie(
        key=auth.config.session_cookie_name,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=auth.config.access_token_expires_minutes * 60,
        path="/",
    )


def clear_session_cookie(auth, response: Response) -> None:
    response.delete_cookie(
        key=auth.config.session_cookie_name,
        httponly=True,
        samesite="lax",
        path="/",
    )
