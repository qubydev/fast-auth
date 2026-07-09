# fast-auth

A minimal auth toolkit for FastAPI, inspired by the quick setup style of better-auth.

```python
from fastapi import FastAPI
from fast_auth import FastAuth

app = FastAPI()
FastAuth().mount(app)
```
