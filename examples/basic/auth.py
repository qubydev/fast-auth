from fast_auth import FastAuth

auth = FastAuth(
    database="sqlite+aiosqlite:///./app.db",
    email_and_password={
        "enabled": True,
    },
)
