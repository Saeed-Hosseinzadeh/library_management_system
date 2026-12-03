import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from library_app.db.models import Base
from library_app.domain.exceptions import ValidationError
from library_app.services.book_service import BookCreateData, BookService, BookUpdateData
from library_app.services.loan_service import BorrowBookData, LoanService
from library_app.services.member_service import MemberCreateData, MemberService


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def loan(session):
    book = BookService().add(session, BookCreateData("Book", "Author", "9780132350884"))
    member = MemberService().add(session, MemberCreateData("M1", "Reader"))
    return LoanService().issue_loan(session, BorrowBookData(member.member_id, book.isbn))


@pytest.mark.parametrize("isbn", ["abc", "9780132350885", "junk9780132350884"])
def test_invalid_isbn_rejected_on_creation(session, isbn):
    with pytest.raises(ValidationError):
        BookService().add(session, BookCreateData("Book", "Author", isbn))


@pytest.mark.parametrize("returned", [False, True])
@pytest.mark.parametrize("entity", ["book", "member"])
def test_deletion_preserves_loan_history(session, loan, returned, entity):
    if returned:
        LoanService().terminate_loan(session, loan.id)
    with pytest.raises(ValidationError):
        if entity == "book":
            BookService().remove(session, loan.book_id)
        else:
            MemberService().remove(session, loan.member_id)


def test_stock_edit_leaves_room_for_returns(session, loan):
    book = loan.book
    with pytest.raises(ValidationError):
        BookService().update(session, book.id, BookUpdateData("Book", "Author", book.isbn))
    LoanService().terminate_loan(session, loan.id)
    assert book.quantity == book.copies_total == 1

def test_history_and_overdue_filter(session, loan):
    from datetime import date, timedelta
    from library_app.repositories.loan_repository import LoanRepository

    repo = LoanRepository()
    assert loan.due_date == loan.loan_date + timedelta(days=14)
    assert repo.list_loans(session, "Overdue") == []
    loan.due_date = date.today() - timedelta(days=1)
    session.flush()
    assert repo.list_loans(session, "Overdue", "M1") == [loan]
    assert repo.list_loans(session, "History", "other") == []
    LoanService().terminate_loan(session, loan.id)
    assert repo.list_loans(session, "Overdue") == []
    assert repo.list_loans(session, "History", "M1") == [loan]
