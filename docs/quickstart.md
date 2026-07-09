# Quickstart

Install:

```bash
pip install fast-auth
```

Create `auth.py`:

Create `.env` next to `auth.py`:

```env
FAST_AUTH_SECRET_KEY=change-this-secret-for-local-development
```

```python
from fast_auth import FastAuth

auth = FastAuth(
    database="sqlite+aiosqlite:///./app.db",
    email_and_password={
        "enabled": True,
    },
)
```

Create database tables:

```bash
fast-auth setup
```

Mount routes:

```python
from fastapi import FastAPI
from auth import auth

app = FastAPI()
app.include_router(auth.router)


@app.get("/protected")
async def protected(user=auth.user()):
    return {"id": user.id, "name": user.name, "email": user.email}
```

Run the included example from the project root:

```bash
fast-auth setup --config examples/basic/auth.py
uvicorn examples.basic.main:app --reload
```

Or from inside `examples/basic`:

```bash
fast-auth setup --config auth.py
uvicorn main:app --reload
```

For SQLite URLs like `sqlite+aiosqlite:///./app.db`, run `setup` and `uvicorn` from the same directory so they use the same database file.
