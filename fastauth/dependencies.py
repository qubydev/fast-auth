from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)


def get_current_user_factory(auth):
    async def get_current_user(
        request: Request,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    ):
        token = request.cookies.get(auth.config.session_cookie_name)
        if token is None and credentials is not None:
            token = credentials.credentials

        if token is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")

        user = await auth.adapter.get_user_by_session_token(token)
        if user is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")

        return user

    return get_current_user
