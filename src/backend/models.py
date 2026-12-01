from sqlalchemy import Boolean, Column, String,Integer, Date, DateTime
from database import Base

class DBBooks(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True)
    isbn = Column(Integer, index=True)
    author = Column(String, index=True)
    publisher = Column(String, index=True)
    publisherYear = Column(Integer, index=True)
    isAvailable = Column(Boolean, index=True)

class DBLoans(Base):
    __tablename__ = 'loans'

    id = Column(Integer, primary_key=True)
    bookID = Column(Integer, index=True)
    userID = Column(Integer, index=True)
    borrowedAt = Column(DateTime, index=True)
    returnedAt = Column(DateTime, index=True)
    status = Column(String, index=True)