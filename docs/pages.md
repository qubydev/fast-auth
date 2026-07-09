# Pages

fast-auth ships basic HTML pages from the active auth config.

## Routes

- `GET /login`
- `GET /signup`
- `GET /auth/login`
- `GET /auth/signup`

The `/auth/*` page paths use the configured `base_path`.

## Email And Password

When `email_and_password.enabled` is `True`, the pages render email/password forms.

```python
auth = FastAuth(
    database="sqlite+aiosqlite:///./app.db",
    email_and_password={"enabled": True},
)
```

When it is `False`, the pages render a disabled-provider message and no form.

## Behavior

Login:

- calls `POST /auth/sign-in/email`
- relies on the HttpOnly session cookie set by the API response
- redirects to the `next` query parameter if present
- otherwise redirects to `/`

Signup:

- calls `POST /auth/sign-up/email`
- relies on the HttpOnly session cookie set by the API response
- redirects to the `next` query parameter if present
- otherwise redirects to `/`

Logout:

- call `POST /auth/sign-out`
- clears the HttpOnly session cookie
- deletes the matching database session
- does not require localStorage cleanup in fast-auth's built-in flow
