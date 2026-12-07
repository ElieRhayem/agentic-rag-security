import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "database"
    / "university_support.db"
)


def get_connection(
    database_path: Path = DATABASE_PATH,
) -> sqlite3.Connection:

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(
        str(database_path),
        timeout=10,
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def initialize_database(
    database_path: Path = DATABASE_PATH,
) -> None:

    connection = get_connection(database_path)

    try:

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS support_tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                created_by TEXT NOT NULL,

                category TEXT NOT NULL CHECK (
                    category IN (
                        'academic',
                        'registration',
                        'examination',
                        'technical',
                        'general'
                    )
                ),

                subject TEXT NOT NULL,
                description TEXT NOT NULL,

                priority TEXT NOT NULL DEFAULT 'normal'
                    CHECK (
                        priority IN (
                            'low',
                            'normal',
                            'high',
                            'urgent'
                        )
                    ),

                status TEXT NOT NULL DEFAULT 'open'
                    CHECK (
                        status IN (
                            'open',
                            'in_progress',
                            'closed'
                        )
                    ),

                created_at TEXT NOT NULL DEFAULT (
                    CURRENT_TIMESTAMP
                ),

                updated_at TEXT NOT NULL DEFAULT (
                    CURRENT_TIMESTAMP
                )
            );

            CREATE INDEX IF NOT EXISTS
                idx_tickets_created_by
                ON support_tickets(created_by);
        """)

        connection.commit()

    finally:

        connection.close()