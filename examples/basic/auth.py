from fast_auth import FastAuth

auth = FastAuth(
    database="sqlite:///./app.db",
    email_and_password={
        "enabled": True,
    },
)
