# Security

Password hashing:

- `pwdlib.PasswordHash.recommended()`

JWT:

- PyJWT
- default algorithm: `HS256`
- payload includes `sub` and `exp`

Secret key loading:

- `FastAuth(secret_key="...")`
- `.env` value `FAST_AUTH_SECRET_KEY`
- `.env` value `AUTH_SECRET`
