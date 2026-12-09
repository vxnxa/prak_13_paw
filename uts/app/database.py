import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

load_dotenv()
# API inventaris memakai DATABASE_URL_UTS; kalau tidak ada, pakai DATABASE_URL.
engine = create_engine(
    os.environ.get("DATABASE_URL_UTS") or os.environ["DATABASE_URL"]
)


class Base(DeclarativeBase):
    pass


def get_db():
    with Session(engine) as db:
        yield db
