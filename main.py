from fastapi import FastAPI
from contextlib import asynccontextmanager

from database import create_db_and_tables
from routers import procedures, hospitals, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield
app = FastAPI(root_path="/logbook/v1", lifespan=lifespan)
app.include_router(procedures.router)
app.include_router(hospitals.router)
app.include_router(users.router)
  
@app.get("/")
async def root():
    return {"message": "Hello Mado !"}


