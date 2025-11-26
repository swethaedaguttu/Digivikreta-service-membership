import os
from pathlib import Path
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./membership.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

Base = declarative_base()


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _read_trigger_sql() -> str:
    trigger_path = Path(__file__).resolve().parent.parent / "db" / "triggers.sql"
    if not trigger_path.exists():
        return ""
    return trigger_path.read_text(encoding="utf-8")


def apply_triggers() -> None:
    sql_script = _read_trigger_sql()
    if not sql_script.strip():
        return

    with engine.begin() as connection:
        if DATABASE_URL.startswith("sqlite"):
            raw_conn = connection.connection
            raw_conn.executescript(sql_script)
        else:
            connection.exec_driver_sql(sql_script)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    apply_triggers()

