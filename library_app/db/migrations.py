from sqlalchemy import inspect

from library_app.db.models import Base


def initialize_database(engine):
    """Upgrade SQLite atomically, retaining unknown due dates for legacy loans."""
    with engine.begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        version = conn.exec_driver_sql("PRAGMA user_version").scalar_one()
        if version > 1:
            raise RuntimeError("This database requires a newer Library Manager.")
        if version == 0:
            inspector = inspect(conn)
            if inspector.has_table("loans"):
                columns = {column["name"] for column in inspector.get_columns("loans")}
                if "due_date" not in columns:
                    conn.exec_driver_sql("ALTER TABLE loans ADD COLUMN due_date DATE")
            Base.metadata.create_all(conn)
            conn.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_active_member_book "
                "ON loans(member_id, book_id) WHERE return_date IS NULL"
            )
            conn.exec_driver_sql("PRAGMA user_version = 1")
