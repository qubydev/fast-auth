# Database

Current adapter:

- `SQLAlchemyAuthAdapter`

Current supported database URL style:

```python
database="sqlite+aiosqlite:///./app.db"
```

For SQLite, relative paths are resolved from the current working directory. Run `fast-auth setup` and your app server from the same project root, or use an absolute SQLite path.

If the auth tables are missing, API routes return a generic 500 response:

```json
{
  "detail": "Internal server error"
}
```

The backend logs a FastAuth setup hint with the configured database URL.

The MVP creates these tables:

- `user`
- `session`
- `account`
- `verification`

The current email/password flow uses:

- `user` for profile data.
- `account` for the credential password.
- `session` for session tokens.

`verification` is reserved as part of the Better Auth-style core schema.
