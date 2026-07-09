from typing import Literal

from pydantic import BaseModel, Field, model_validator


class EmailAndPasswordConfig(BaseModel):
    enabled: bool = True


class FastAuthConfig(BaseModel):
    secret_key: str = Field(min_length=1)
    database_url: str = Field(min_length=1)
    base_path: str = "/auth"
    access_token_expires_minutes: int = Field(default=60, gt=0)
    token_algorithm: str = "HS256"
    session_cookie_name: str = Field(default="fast_auth_session", min_length=1)
    session_cookie_secure: bool = False
    session_cookie_samesite: Literal["lax", "strict", "none"] = "lax"
    session_cookie_domain: str | None = None
    session_cookie_path: str = "/"
    email_and_password: EmailAndPasswordConfig = Field(
        default_factory=EmailAndPasswordConfig
    )

    @model_validator(mode="after")
    def validate_cookie_settings(self):
        if self.session_cookie_samesite == "none" and not self.session_cookie_secure:
            raise ValueError(
                "session_cookie_secure must be True when "
                "session_cookie_samesite is 'none'."
            )

        if not self.session_cookie_path.startswith("/"):
            raise ValueError("session_cookie_path must start with '/'.")

        return self
