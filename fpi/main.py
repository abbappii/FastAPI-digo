from fastapi import FastAPI
from .database import engine, Base
from .routers import auth, bank

app = FastAPI(title="Travel Ai")

app.include_router(auth.router)
app.include_router(bank.router)


@app.get("/")
def root():
    return {"message": "FastAPI G Journey is working now!!!"}
