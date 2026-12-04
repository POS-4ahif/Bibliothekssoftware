import json
import os
from datetime import datetime

import uvicorn
from fastapi import FastAPI

from database import engine, SessionLocal
import models
from routers import books, loans

# Testdaten nur laden, wenn die Datenbank gerade neu angelegt wird.
# Echte Daten werden so nie überschrieben, auch wenn alle Bücher gelöscht wurden.
NEW_DB = not os.path.exists(engine.url.database)

models.Base.metadata.create_all(bind=engine)

TESTDATA = os.path.join(os.path.dirname(__file__), "04-01_library_testdata_v2.json")

def to_datetime(value):
    # "2026-11-01T10:15:00Z" (UTC) -> lokale Zeit ohne Zeitzone, wie datetime.now()
    return datetime.fromisoformat(value).astimezone().replace(tzinfo=None) if value else None

def load_testdata():
    with open(TESTDATA, encoding="utf-8") as f:
        data = json.load(f)
    db = SessionLocal()
    for book in data["books"]:
        db.add(models.DBBooks(**book))
    for loan in data["loans"]:
        for key in ("borrowedAt", "dueDate", "returnedAt"):
            loan[key] = to_datetime(loan[key])
        db.add(models.DBLoans(**loan))
    db.commit()
    db.close()

if NEW_DB and os.path.exists(TESTDATA):
    load_testdata()

app = FastAPI(title="Bibliothek", description="Bibliothekssoftware", version="1.0.0")

@app.get("/")
def root():
    return {"message":"Besuche /docs für die Swagger UI"}

app.include_router(books.router)
app.include_router(loans.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
