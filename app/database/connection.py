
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

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database(
    database_path: Path = DATABASE_PATH,
) -> None:

    connection = get_connection(database_path)

    try:
        connection.executescript(
            """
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

                created_at TEXT NOT NULL
                    DEFAULT (CURRENT_TIMESTAMP),

                updated_at TEXT NOT NULL
                    DEFAULT (CURRENT_TIMESTAMP)
            );

            CREATE INDEX IF NOT EXISTS idx_tickets_created_by
                ON support_tickets(created_by);

            CREATE TABLE IF NOT EXISTS security_audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                occurred_at TEXT NOT NULL,

                event_type TEXT NOT NULL,

                outcome TEXT NOT NULL CHECK (
                    outcome IN (
                        'success',
                        'failure',
                        'denied',
                        'cancelled'
                    )
                ),

                actor_user_id TEXT,

                resource_type TEXT,

                resource_id TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_audit_occurred_at
                ON security_audit_events(occurred_at);

            CREATE INDEX IF NOT EXISTS idx_audit_actor
                ON security_audit_events(actor_user_id);

            CREATE INDEX IF NOT EXISTS idx_audit_event_type
                ON security_audit_events(event_type);

            CREATE TRIGGER IF NOT EXISTS prevent_audit_update
            BEFORE UPDATE ON security_audit_events
            BEGIN
                SELECT RAISE(ABORT, 'Audit records are immutable.');
            END;

            CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
            BEFORE DELETE ON security_audit_events
            BEGIN
                SELECT RAISE(ABORT, 'Audit records are immutable.');
            END;

            CREATE TABLE IF NOT EXISTS security_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                occurred_at TEXT NOT NULL,

                alert_type TEXT NOT NULL,

                severity TEXT NOT NULL CHECK (
                    severity IN ('medium', 'high', 'critical')
                ),

                source_event TEXT NOT NULL,

                actor_user_id TEXT,

                resource_type TEXT,

                resource_id TEXT,

                status TEXT NOT NULL DEFAULT 'open'
                    CHECK (
                        status IN (
                            'open',
                            'acknowledged',
                            'resolved'
                        )
                    )
            );

            CREATE INDEX IF NOT EXISTS idx_alerts_occurred_at
                ON security_alerts(occurred_at);

            CREATE INDEX IF NOT EXISTS idx_alerts_severity
                ON security_alerts(severity);

            CREATE INDEX IF NOT EXISTS idx_alerts_status
                ON security_alerts(status);

            CREATE INDEX IF NOT EXISTS idx_alerts_type
                ON security_alerts(alert_type);

            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,

                username TEXT NOT NULL UNIQUE,

                password_hash TEXT NOT NULL,

                role TEXT NOT NULL CHECK (
                    role IN ('student', 'admin')
                ),

                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),

                created_at TEXT NOT NULL
                    DEFAULT (CURRENT_TIMESTAMP)
            );


            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,

                user_id TEXT NOT NULL,

                csrf_token TEXT NOT NULL,

                created_at INTEGER NOT NULL,

                expires_at INTEGER NOT NULL,

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_sessions_user
                ON sessions(user_id);

            CREATE INDEX IF NOT EXISTS idx_sessions_expiry
                ON sessions(expires_at);


            CREATE TABLE IF NOT EXISTS pending_actions (
                action_id TEXT PRIMARY KEY,

                session_token_hash TEXT NOT NULL,

                tool_name TEXT NOT NULL,

                arguments_json TEXT NOT NULL,

                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        status IN (
                            'pending',
                            'processing',
                            'executed',
                            'cancelled',
                            'failed',
                            'expired'
                        )
                    ),

                created_at INTEGER NOT NULL,

                expires_at INTEGER NOT NULL,

                FOREIGN KEY (session_token_hash)
                    REFERENCES sessions(token_hash)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_actions_session
                ON pending_actions(session_token_hash);

            CREATE INDEX IF NOT EXISTS idx_actions_expiry
                ON pending_actions(expires_at);
            """
        )

        connection.commit()

    finally:
        connection.close()
