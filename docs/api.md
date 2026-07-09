# Public API

## `FastAuth`

Import:

```python
from fast_auth import FastAuth
```

Constructor:

```python
FastAuth(
    database: str,
    secret_key: str | None = None,
    adapter=None,
    base_path: str = "/auth",
    access_token_expires_minutes: int = 60,
    email_and_password: bool | dict | EmailAndPasswordConfig = True,
)
```

Attributes:

- `auth.router`: FastAPI router containing auth routes.
- `auth.config`: validated `FastAuthConfig`.
- `auth.adapter`: current database adapter.

`database` accepts SQLite, PostgreSQL, and MySQL/MariaDB SQLAlchemy URLs. Common sync-looking URLs are normalized to async drivers internally, for example `postgresql://...` becomes `postgresql+asyncpg://...`.

Methods:

- `auth.user()`: returns a FastAPI dependency that resolves the current authenticated user.
- `auth.mount(app)`: includes `auth.router` on a FastAPI app.

## Config

### `FastAuthConfig`

- `secret_key: str`
- `database_url: str`
- `base_path: str = "/auth"`
- `access_token_expires_minutes: int = 60`
- `token_algorithm: str = "HS256"`
- `session_cookie_name: str = "fast_auth_session"`
- `email_and_password: EmailAndPasswordConfig`

`access_token_expires_minutes` currently controls session token lifetime.

### `EmailAndPasswordConfig`

- `enabled: bool = True`

Secret key loading:

- pass `secret_key=...` directly, or
- set `FAST_AUTH_SECRET_KEY` in `.env` next to `auth.py`, or
- set `AUTH_SECRET` in `.env` next to `auth.py`.
