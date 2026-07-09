from fastapi import FastAPI

try:
    from .auth import auth
except ImportError:
    from auth import auth

app = FastAPI()
app.include_router(auth.router)


@app.get("/")
async def root():
    return {"message": "fast-auth basic example"}


@app.get("/protected")
async def protected(user=auth.user()):
    return {"id": user.id, "name": user.name, "email": user.email}
