# Routes

Default base path:

```text
/auth
```

## Pages

- `GET /login`
- `GET /signup`
- `GET /auth/login`
- `GET /auth/signup`

The page routes are rendered from the current auth config.

## `POST /auth/sign-up/email`

Better Auth-style email/password signup endpoint.

Alias:

- `POST /auth/signup`

Request:

```json
{
  "name": "Dev",
  "email": "dev@example.com",
  "password": "secret123"
}
```

Response:

```json
{
  "access_token": "session-token",
  "token_type": "bearer",
  "user": {
    "id": "user-id",
    "name": "Dev",
    "email": "dev@example.com"
  }
}
```

The response also sets an HttpOnly session cookie.

## `POST /auth/sign-in/email`

Better Auth-style email/password sign-in endpoint.

Alias:

- `POST /auth/login`

Request:

```json
{
  "email": "dev@example.com",
  "password": "secret123"
}
```

Response:

```json
{
  "access_token": "session-token",
  "token_type": "bearer",
  "user": {
    "id": "user-id",
    "name": "Dev",
    "email": "dev@example.com"
  }
}
```

The response also sets an HttpOnly session cookie.

## `POST /auth/sign-out`

Signs out the current session.

Alias:

- `POST /auth/logout`

Request:

- Uses the HttpOnly session cookie, or
- uses `Authorization: Bearer <access_token>`.

Response:

```json
{
  "success": true
}
```

The route deletes the matching session row, clears the session cookie, and stays successful even when no active session token is present.

## `GET /auth/session`

Returns the current user from the session cookie or bearer token.

Alias:

- `GET /auth/me`

Response:

```json
{
  "id": "user-id",
  "name": "Dev",
  "email": "dev@example.com"
}
```
