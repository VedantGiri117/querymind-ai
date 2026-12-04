from sqlalchemy import create_engine, text

from app.core.config import settings

readonly_engine = create_engine(
    settings.readonly_database_url,
    pool_pre_ping=True,
    pool_size=2,
    max_overflow=0,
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


def check_readonly_connection() -> dict:
    with readonly_engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT
                    current_user AS username,
                    current_database() AS database_name,
                    current_setting(
                        'transaction_read_only'
                    ) AS read_only,
                    current_setting(
                        'statement_timeout'
                    ) AS statement_timeout
            """)
        )

        return dict(result.mappings().one())
