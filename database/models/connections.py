from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.orm import sessionmaker
from .config import DATABASE_URL, ECHO

# Validate DATABASE_URL before creating engine
if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is not set. Please create a .env file with DATABASE_URL."
        " Example: DATABASE_URL=postgresql://user:password@localhost:5432/dbname"
    )

# create_engine prepares the DB connection factory (doesn't open immediately)
engine = create_engine(DATABASE_URL, echo=ECHO, future=True)

# sessionmaker creates Session instances (similar to TypeORM connection.manager)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session
)

def get_session():
    with SessionLocal() as session:
        yield session
