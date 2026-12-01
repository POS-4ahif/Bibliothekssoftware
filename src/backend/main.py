import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette import status
from starlette.responses import JSONResponse

from database import engine
import models
from routers import books, loans

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="mYaPP", description="mYaPP", version="1.0.0")

@app.get("/")
def root():
    return {"message":"Besuche /docs für die Swagger UI"}

app.include_router(books.router)
app.include_router(loans.router)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)