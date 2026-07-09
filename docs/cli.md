# CLI

## `fast-auth setup`

Loads an `auth.py` file, reads the exported `auth = FastAuth(...)` instance, and creates FastAuth tables.

Default config lookup paths:

- `./auth.py`
- `./app/auth.py`
- `./lib/auth.py`
- `./src/auth.py`
- `./src/app/auth.py`
- `./src/lib/auth.py`

Options:

- `--config PATH`, `-c PATH`: use a specific config file.
- `--force`, `-f`: drop and recreate FastAuth tables.

Behavior:

- Aborts if the config file is missing.
- Aborts if the config file does not define `auth`.
- Aborts if `auth` is not a `FastAuth` instance.
- Aborts if the database URL is missing.
- Aborts if FastAuth tables already exist, unless `--force` is used.
- For relative SQLite URLs, resolves the database path from the current working directory. Run `fast-auth setup` and `uvicorn` from the same directory.
