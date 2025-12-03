from database.models.connections import engine
from sqlmodel import Session
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.middleware.authentication import JWTAuthenticationMiddleware
from sqlalchemy import text
from app.routers import user, facebook, whatsapp, instagram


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

# Add JWT authentication middleware
app.add_middleware(JWTAuthenticationMiddleware)

app.include_router(user.router)
app.include_router(facebook.router)
app.include_router(whatsapp.router)
app.include_router(instagram.router)


@app.get("/")
def read_root():
    return {"Hello": "World"}


