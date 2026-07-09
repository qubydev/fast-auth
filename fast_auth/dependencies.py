from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .security.tokens import decode_access_token

bearer = HTTPBearer(auto_error=False)


def get_current_user_factory(auth):
    async def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    ):
        if credentials is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")

        try:
            payload = decode_access_token(
                credentials.credentials,
                auth.config.secret_key,
                auth.config.token_algorithm,
            )
            user_id = payload.get("sub")
        except Exception as exc:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication",
            ) from exc

        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid authentication")

        user = await auth.adapter.get_user_by_id(str(user_id))
        if user is None:
            raise HTTPException(status_code=401, detail="Invalid authentication")

        return user

    return get_current_user
