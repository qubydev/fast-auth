from fastapi import FastAPI

from fast_auth import FastAuth

app = FastAPI()
auth = FastAuth()
auth.mount(app)
