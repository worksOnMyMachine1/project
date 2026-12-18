from flask import current_app, g
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


def init_db(app) -> None:
    engine = create_engine(app.config["DATABASE_URL"], pool_pre_ping=True)
    if engine.dialect.name == "sqlite":
        # SQLite needs this setting to enforce the same foreign keys as MySQL.
        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _record):
            cursor = connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    app.extensions["asset_engine"] = engine
    app.extensions["asset_session_factory"] = sessionmaker(
        bind=engine, expire_on_commit=False
    )
    app.teardown_appcontext(close_session)


def get_session():
    if "db_session" not in g:
        g.db_session = current_app.extensions["asset_session_factory"]()
    return g.db_session


def close_session(_error=None) -> None:
    session = g.pop("db_session", None)
    if session is not None:
        session.close()
