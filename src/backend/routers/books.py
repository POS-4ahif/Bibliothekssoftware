from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from fastapi_restful.cbv import cbv
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from starlette import status

import models
from database import get_db
from routers.base import BaseAPI

router = APIRouter(prefix="/books", tags=["books"])

class BooksBase(BaseModel):
    isbn: str
    title: str = Field(..., min_length=1, max_length=100)
    author: str = Field(..., min_length=3, max_length=50)
    publisher: str | None = Field(default=None, max_length=50)
    publishedYear: int | None = None
    isAvailable: bool = True

class BooksCreate(BooksBase):
    # Validator nur beim Anlegen: in den Testdaten steht eine ISBN mit 12 Ziffern,
    # die soll trotzdem noch ausgegeben werden können
    @field_validator('isbn')
    @classmethod
    def check_isbn(cls, value: str):
        if not value.isdigit() or len(value) not in (10, 13):
            raise ValueError('ISBN muss aus 10 oder 13 Ziffern bestehen')
        return value

class BooksResponse(BooksBase):
    id: int


@cbv(router)
class BookAPI(BaseAPI):
    db: Session = Depends(get_db)    # pyright: ignore[reportAssignmentType]

    # Use Case 3 + 4: Bestand anzeigen, optional mit Suchbegriff (Titel, Autor oder ISBN)
    @router.get("/", response_model=list[BooksResponse])
    def get_books(self, q: str | None = None):
        books = self.db.query(models.DBBooks).all()
        if q:
            q = q.lower()
            books = [b for b in books if q in b.title.lower() or q in b.author.lower() or q in b.isbn]
        return books

    @router.get("/{book_id}", response_model=BooksResponse)
    def get_book(self, book_id: int):
        return self.get_or_404(self.db, models.DBBooks, book_id)

    # Use Case 5: Bibliothekar fügt Buch hinzu
    @router.post("/", response_model=BooksResponse, status_code=status.HTTP_201_CREATED)
    def create_book(self, book: BooksCreate):
        db_book = models.DBBooks(**book.model_dump())
        self.db.add(db_book)
        self.db.commit()
        self.db.refresh(db_book)
        return db_book

    # Use Case 6: Bibliothekar entfernt Buch aus dem Bestand
    @router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_book(self, book_id: int):
        book = self.get_or_404(self.db, models.DBBooks, book_id)
        if not book.isAvailable:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Buch ist gerade ausgeliehen")
        self.db.delete(book)
        self.db.commit()
