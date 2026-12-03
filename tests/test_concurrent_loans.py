from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from sqlalchemy.orm import scoped_session, sessionmaker

from library_app.config.settings import Settings
from library_app.controllers.book_controller import BookController
from library_app.controllers.loan_controller import LoanController
from library_app.controllers.member_controller import MemberController
from library_app.db import session as database
from library_app.db.migrations import initialize_database


def test_two_readers_compete_for_last_copy(tmp_path, monkeypatch):
    settings = Settings(f"sqlite:///{tmp_path / 'race.db'}")
    monkeypatch.setattr(database, "get_settings", lambda: settings)
    engine = database.create_db_engine()
    initialize_database(engine)
    factory = scoped_session(sessionmaker(bind=engine, expire_on_commit=False))
    monkeypatch.setattr(database, "SessionLocal", factory)
    isbn = "9780132350884"
    assert BookController().add_book("Book", "Author", isbn).success
    for member in ("A", "B"):
        assert MemberController().add_member(member, member).success
    start = Barrier(2)

    def issue(member):
        start.wait(timeout=10)
        return LoanController().issue_loan(member, isbn)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(issue, ("A", "B")))
    assert sum(result.success for result in results) == 1
    assert [r.message for r in results if not r.success] == ["No available copies for this book."]
    assert len(LoanController().get_active_loans().data) == 1
    assert BookController().list_books().data[0].quantity == 0
    engine.dispose()
