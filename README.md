# fast-auth

A minimal authentication toolkit for FastAPI, inspired by the quick setup style of better-auth.

fast-auth is experimental and currently focused on the MVP flow: email/password signup, email/password login, JWT access tokens, and a `auth.user()` dependency.

## Install

```bash
pip install fast-auth
```

## Basic Usage

```python
from fastapi import FastAPI
from fast_auth import FastAuth
from fast_auth.adapters.sqlalchemy import SQLAlchemyAuthAdapter

app = FastAPI()

adapter = SQLAlchemyAuthAdapter(
    session_factory=session_factory,
    user_model=User,
)

auth = FastAuth(
    secret_key="change-this-secret-for-local-development",
    adapter=adapter,
)

app.include_router(auth.router)


@app.get("/protected")
async def protected(user=auth.user()):
    return {"id": user.id, "email": user.email}
```

## Routes

- `POST /auth/signup`
- `POST /auth/login`
- `GET /auth/me`

## Example

```bash
uvicorn examples.basic.main:app --reload
```
