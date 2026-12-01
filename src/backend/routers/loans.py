from datetime import date, datetime

from fastapi import APIRouter
from fastapi.params import Depends
from fastapi_restful.cbv import cbv
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import Integer, values
from sqlalchemy.orm import Session

import models
from database import get_db
from routers.base import BaseAPI

router = APIRouter(prefix="/loans", tags=["loans"])

class LoanCreate(BaseModel):
    bookID: int
    userID: int
    borrowedAt: datetime
    returned: datetime
    status: str = Field(..., max_digits=10)

class LoanResponse(LoanCreate):
    id: int