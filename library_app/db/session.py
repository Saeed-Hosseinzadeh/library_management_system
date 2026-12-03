from contextlib import contextmanager

from sqlalchemy import create_engine, event
from sqlalchemy.orm import scoped_session, sessionmaker

from library_app.config.settings import get_settings


def create_db_engine():
    """Create the SQLAlchemy engine."""
    settings = get_settings()
    connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
    database_engine = create_engine(settings.database_url, connect_args=connect_args, future=True)

    @event.listens_for(database_engine, "connect")
    def configure_connection(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    return database_engine


engine = create_db_engine()
SessionLocal = scoped_session(
    sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
)


def get_session():
    """Return a scoped session."""
    return SessionLocal()


@contextmanager
def session_scope():
    """Provide a transactional session."""
    session = SessionLocal()
    try:
        # Serialize desktop transactions before reading stock or loan history.
        session.connection().exec_driver_sql("BEGIN IMMEDIATE")
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
        SessionLocal.remove()
