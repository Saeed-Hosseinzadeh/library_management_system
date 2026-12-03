from datetime import date, timedelta

from sqlalchemy import create_engine, text

from library_app.db.migrations import initialize_database
from library_app.db.models import Loan


def test_upgrade_preserves_existing_loan(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as conn:
        conn.exec_driver_sql("CREATE TABLE loans (id INTEGER PRIMARY KEY, book_id INTEGER, member_id INTEGER, loan_date DATE, return_date DATE)")
        conn.exec_driver_sql("INSERT INTO loans VALUES (1, 2, 3, '2026-01-02', NULL)")
    initialize_database(engine)
    initialize_database(engine)
    with engine.connect() as conn:
        assert conn.execute(text("SELECT id, due_date FROM loans")).one() == (1, None)
        assert conn.exec_driver_sql("pragma user_version").scalar() == 1
    engine.dispose()
