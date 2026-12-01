from fastapi import APIRouter
from fastapi.params import Depends
from fastapi_restful.cbv import cbv
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import Integer, values
from sqlalchemy.orm import Session

import models
from database import get_db
from routers.base import BaseAPI

router = APIRouter(prefix="/books", tags=["books"])

class BooksCreate(BaseModel):
    isbn: int
    author: str = Field(..., min_length=3, max_length=30)
    publisher: str = Field(..., min_length=3, max_length=30)
    publisherYear: int
    isAvailable: bool

class BooksResponse(BooksCreate):
    id: int


@cbv(router)
class BookAPI(BaseAPI):
    db: Session = Depends(get_db)    # pyright: ignore[reportAssignmentType]

    @router.get("/", response_model=list[BooksResponse])
    def getbooks(self):
        return self.db.query(models.DBBooks).all()