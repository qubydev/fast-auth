from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    MetaData,
    String,
    Table,
    Text,
)
from sqlalchemy.sql import func

metadata = MetaData()


def timestamp_column(name: str) -> Column:
    return Column(
        name,
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


user = Table(
    "user",
    metadata,
    Column("id", String, primary_key=True),
    Column("name", String, nullable=False),
    Column("email", String, unique=True, index=True, nullable=False),
    Column("email_verified", Boolean, nullable=False, default=False),
    Column("image", String),
    timestamp_column("created_at"),
    timestamp_column("updated_at"),
)

session = Table(
    "session",
    metadata,
    Column("id", String, primary_key=True),
    Column("user_id", String, ForeignKey("user.id"), nullable=False, index=True),
    Column("token", String, unique=True, nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    timestamp_column("created_at"),
    timestamp_column("updated_at"),
)

account = Table(
    "account",
    metadata,
    Column("id", String, primary_key=True),
    Column("user_id", String, ForeignKey("user.id"), nullable=False, index=True),
    Column("provider_id", String, nullable=False),
    Column("account_id", String, nullable=False),
    Column("password", String),
    timestamp_column("created_at"),
    timestamp_column("updated_at"),
)

verification = Table(
    "verification",
    metadata,
    Column("id", String, primary_key=True),
    Column("identifier", String, nullable=False, index=True),
    Column("value", Text, nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    timestamp_column("created_at"),
    timestamp_column("updated_at"),
)

tables = [user, session, account, verification]
table_names = [table.name for table in tables]
