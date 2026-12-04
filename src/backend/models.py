from sqlalchemy import Boolean, Column, String, Integer, DateTime
from database import Base

# Spaltennamen = Schlüssel in 04-01_library_testdata_v2.json

class DBBooks(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True)
    isbn = Column(String, index=True)  # String, weil eine ISBN mit 0 beginnen kann
    title = Column(String, index=True)
    author = Column(String, index=True)
    publisher = Column(String)
    publishedYear = Column(Integer)
    isAvailable = Column(Boolean, default=True)

class DBLoans(Base):
    __tablename__ = 'loans'

    id = Column(Integer, primary_key=True)
    bookId = Column(Integer, index=True)
    userId = Column(Integer, index=True)
    borrowedAt = Column(DateTime)
    dueDate = Column(DateTime)
    returnedAt = Column(DateTime, nullable=True)
    status = Column(String, index=True)  # ACTIVE, OVERDUE, RETURNED
