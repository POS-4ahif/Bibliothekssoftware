from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from fastapi_restful.cbv import cbv
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette import status

import models
from database import get_db
from routers.base import BaseAPI

router = APIRouter(prefix="/loans", tags=["loans"])

LOAN_DAYS = 28  # wie in den Testdaten: dueDate = borrowedAt + 28 Tage

# Datum, Rückgabefrist und Status setzt der Server, der User sagt nur welches Buch
class LoanCreate(BaseModel):
    bookId: int
    userId: int

class LoanResponse(LoanCreate):
    id: int
    borrowedAt: datetime
    dueDate: datetime
    returnedAt: datetime | None
    status: str


@cbv(router)
class LoanAPI(BaseAPI):
    db: Session = Depends(get_db)    # pyright: ignore[reportAssignmentType]

    @router.get("/", response_model=list[LoanResponse])
    def get_loans(self):
        loans = self.db.query(models.DBLoans).all()
        # Abgelaufene Verleihe auf OVERDUE setzen
        for loan in loans:
            if loan.status == "ACTIVE" and loan.dueDate < datetime.now():
                loan.status = "OVERDUE"
        self.db.commit()
        return loans

    @router.get("/{loan_id}", response_model=LoanResponse)
    def get_loan(self, loan_id: int):
        return self.get_or_404(self.db, models.DBLoans, loan_id)

    # Use Case 1: User leiht ein Buch aus
    @router.post("/", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
    def create_loan(self, loan: LoanCreate):
        book = self.get_or_404(self.db, models.DBBooks, loan.bookId)
        if not book.isAvailable:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Buch ist bereits ausgeliehen")

        now = datetime.now()
        db_loan = models.DBLoans(**loan.model_dump(), borrowedAt=now,
                                 dueDate=now + timedelta(days=LOAN_DAYS), status="ACTIVE")
        book.isAvailable = False
        self.db.add(db_loan)
        self.db.commit()
        self.db.refresh(db_loan)
        return db_loan

    # Use Case 2: User gibt ein Buch zurück
    @router.patch("/{loan_id}/return", response_model=LoanResponse)
    def return_loan(self, loan_id: int):
        loan = self.get_or_404(self.db, models.DBLoans, loan_id)
        if loan.status == "RETURNED":
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Buch wurde schon zurückgegeben")

        loan.status = "RETURNED"
        loan.returnedAt = datetime.now()
        book = self.db.query(models.DBBooks).filter(models.DBBooks.id == loan.bookId).first()
        if book:  # Buch könnte inzwischen gelöscht worden sein
            book.isAvailable = True
        self.db.commit()
        self.db.refresh(loan)
        return loan
