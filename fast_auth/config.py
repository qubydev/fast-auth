from pydantic import BaseModel, Field


class EmailAndPasswordConfig(BaseModel):
    enabled: bool = True


class FastAuthConfig(BaseModel):
    secret_key: str = Field(min_length=1)
    database_url: str = Field(min_length=1)
    base_path: str = "/auth"
    access_token_expires_minutes: int = 60
    token_algorithm: str = "HS256"
    session_cookie_name: str = "fast_auth_session"
    email_and_password: EmailAndPasswordConfig = Field(
        default_factory=EmailAndPasswordConfig
    )
