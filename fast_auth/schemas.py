from pydantic import BaseModel, ConfigDict, EmailStr


class SignupInput(BaseModel):
    email: EmailStr
    password: str


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class TokenOutput(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
