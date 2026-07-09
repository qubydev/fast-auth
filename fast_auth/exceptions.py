from fastapi import HTTPException


class InvalidCredentials(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=401, detail="Invalid credentials")


class UserAlreadyExists(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="User already exists")


class UserNotFound(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=404, detail="User not found")


class DatabaseNotSetup(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=500,
            detail="Internal server error",
        )
