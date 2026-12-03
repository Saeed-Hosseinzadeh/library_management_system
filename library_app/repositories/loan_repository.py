from __future__ import annotations

from datetime import date
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from library_app.db.models import Loan, Member


class LoanRepository:
    """Persistence operations for loans."""

    def get_active_loans(self, session: Session) -> Sequence[Loan]:
        """Return all active loans with eager-loaded book and member relations."""
        return self.list_loans(session, "Active")

    def list_loans(self, session, status, member_id=""):
        statement = select(Loan).options(joinedload(Loan.book), joinedload(Loan.member))
        if status in ("Active", "Overdue"):
            statement = statement.where(Loan.return_date.is_(None))
        if status == "Overdue":
            statement = statement.where(Loan.due_date < date.today())
        if member_id:
            statement = statement.join(Loan.member).where(Member.member_id == member_id)
        return session.scalars(statement.order_by(Loan.loan_date.desc(), Loan.id.desc())).all()

    def get_by_id(self, session: Session, id: int) -> Loan | None:
        """Return a loan by primary key with eager-loaded relations."""
        statement = (
            select(Loan)
            .options(
                joinedload(Loan.book),
                joinedload(Loan.member),
            )
            .where(Loan.id == id)
        )
        return session.execute(statement).scalar_one_or_none()

    def add(self, session: Session, loan: Loan) -> Loan:
        """Add a loan to the session."""
        session.add(loan)
        session.flush()
        return loan