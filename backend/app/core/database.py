from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Create the SQLAlchemy Engine connected to Supabase
# Supabase uses connection pooling on port 6543, which works perfectly with create_engine
engine = create_engine(
    settings.DATABASE_URL, 
    pool_pre_ping=True, 
    pool_size=5,
    max_overflow=10
)

# Create a configured "Session" class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our declarative models
Base = declarative_base()

# Dependency to get a database session per request in FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
