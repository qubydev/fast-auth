from pydantic import BaseModel, Field


class FastAuthConfig(BaseModel):
    secret_key: str = Field(min_length=1)
    access_token_expires_minutes: int = 60
    token_algorithm: str = "HS256"
