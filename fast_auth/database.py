from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

DRIVER_EXTRAS = {
    "postgresql+asyncpg": "postgres",
    "mysql+asyncmy": "mysql",
    "mariadb+asyncmy": "mysql",
}


def normalize_database_url(database_url: str) -> str:
    drivername = _get_drivername(database_url)

    replacements = {
        "sqlite": "sqlite+aiosqlite",
        "postgres": "postgresql+asyncpg",
        "postgresql": "postgresql+asyncpg",
        "mysql": "mysql+asyncmy",
        "mariadb": "mariadb+asyncmy",
    }
    replacement = replacements.get(drivername)
    if replacement is None:
        return database_url

    return database_url.replace(f"{drivername}://", f"{replacement}://", 1)


def database_install_hint(database_url: str) -> str | None:
    drivername = _get_drivername(database_url)
    extra = DRIVER_EXTRAS.get(drivername)
    if extra is None:
        return None

    return f"Install the database driver with `pip install fast-auth[{extra}]`."


def _get_drivername(database_url: str) -> str:
    try:
        return make_url(database_url).drivername
    except ArgumentError:
        return database_url.split("://", 1)[0]
