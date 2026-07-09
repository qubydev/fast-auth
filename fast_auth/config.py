from pydantic import BaseModel, Field


class AuthConfig(BaseModel):
    route_prefix: str = "/auth"
    route_tag: str = "auth"
    secret_key: str = Field(default="change-me", min_length=1)
    token_expire_seconds: int = 60 * 60 * 24 * 7
