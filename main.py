from database.models.connections import engine
from sqlmodel import Session
from fastapi import FastAPI
from sqlalchemy import text


app = FastAPI(root_path="/api")

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.on_event("startup")
def connect_to_db():
    try:
        with Session(engine) as session:
            session.exec(text("SELECT 1"))
        print("Database connection established")
    except Exception as e:
        print("Database connection failed:", e)
        raise e

@app.on_event("shutdown")
def close_connection_pool():
    engine.dispose()  # Close all connections
    print("Connection pool closed")


