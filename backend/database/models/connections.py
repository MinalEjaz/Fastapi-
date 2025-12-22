from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.orm import sessionmaker
from .config import DATABASE_URL, ECHO

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is not set. Please create a .env file with DATABASE_URL."
        " Example: DATABASE_URL=postgresql://user:password@localhost:5432/dbname"
    )


engine = create_engine(DATABASE_URL, echo=ECHO, future=True)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session
)

def get_session():
    with SessionLocal() as session:
        yield session
