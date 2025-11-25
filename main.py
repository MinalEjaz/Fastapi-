from database.models.connections import engine
from sqlmodel import Session
from fastapi import FastAPI
from contextlib import asynccontextmanager
# from fastapi.middleware.cors import CORSMiddleware
from app.middleware import JWTAuthenticationMiddleware, AdminCheckMiddleware
from sqlalchemy import text
from app.routers import user


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        with Session(engine) as session:
            session.execute(text("SELECT 1"))
        print("Database connection established")
    except Exception as e:
        print("Database connection failed:", e)
        raise e
    yield
    # Shutdown
    engine.dispose()  # Close all connections
    print("Connection pool closed")


app = FastAPI(root_path="/api", lifespan=lifespan)

# Add middlewares (order matters - JWT first, then Admin check)
app.add_middleware(AdminCheckMiddleware)  # Admin check runs second
app.add_middleware(JWTAuthenticationMiddleware)  # JWT auth runs first

app.include_router(user.router)


@app.get("/")
def read_root():
    return {"Hello": "World"}


