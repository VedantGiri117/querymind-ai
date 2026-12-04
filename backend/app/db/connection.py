from sqlalchemy import create_engine, text

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    pool_timeout=5,
    connect_args={
        "connect_timeout": 5,
        "sslmode": settings.postgres_sslmode,
        **(
            {"sslrootcert": settings.postgres_sslrootcert}
            if settings.postgres_sslrootcert
            else {}
        ),
    },
)


def check_database_connection() -> bool:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return result.scalar_one() == 1
