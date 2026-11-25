import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# Get the Database URL from .env (defaults to local SQLite if not found)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dfi_project.db")

# Create the SQLAlchemy engine for SQLite
# check_same_thread=False is needed only for SQLite to allow multiple threads in FastAPI
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Create a session factory for database operations
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our database models (tables) to inherit from
Base = declarative_base()

# Dependency function to get a database session in our API routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        