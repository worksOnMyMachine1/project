import os
from sqlalchemy import Engine, create_engine

def make_engine(*, echo: bool = False) -> Engine:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("Set DATABASE_URL to your MySQL practice database.")
    return create_engine(url, echo=echo)