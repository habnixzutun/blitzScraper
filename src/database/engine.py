import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

USR = os.getenv("USR")
PASSWD = os.getenv("PASSWD")
SERVER = os.getenv("SERVER")
PORT = os.getenv("PORT")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = f"postgresql+psycopg2://{USR}:{PASSWD}@{SERVER}:{PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


def get_db():
    """Dependency für FastAPI, hier nur als Utility."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
