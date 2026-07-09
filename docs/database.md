# Database

Current adapter:

- `SQLAlchemyAuthAdapter`

Default install supports SQLite. For other MVP databases, install the matching driver extra:

```bash
pip install "fast-auth[postgres]"
pip install "fast-auth[mysql]"
pip install "fast-auth[all]"
```

Supported MVP database targets:

| Database | Install | URL examples |
| --- | --- | --- |
| SQLite | `pip install fast-auth` | `sqlite:///./app.db`, `sqlite+aiosqlite:///./app.db` |
| PostgreSQL | `pip install "fast-auth[postgres]"` | `postgresql://user:pass@host/db`, `postgresql+asyncpg://user:pass@host/db` |
| Neon | `pip install "fast-auth[postgres]"` | Neon's normal Postgres connection string |
| Supabase Postgres | `pip install "fast-auth[postgres]"` | Supabase's normal Postgres connection string |
| MySQL/MariaDB | `pip install "fast-auth[mysql]"` | `mysql://user:pass@host/db`, `mysql+asyncmy://user:pass@host/db` |

fast-auth normalizes common SQLAlchemy URLs to async driver URLs internally:

- `sqlite://` becomes `sqlite+aiosqlite://`
- `postgres://` and `postgresql://` become `postgresql+asyncpg://`
- `mysql://` becomes `mysql+asyncmy://`
- `mariadb://` becomes `mariadb+asyncmy://`

Example:

```python
database="sqlite:///./app.db"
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
