from contextlib import contextmanager
from typing import Generator

import sqlalchemy as sa
import sqlalchemy.orm as orm
from sqlalchemy.orm import Session

SqlAlchemyBase = orm.declarative_base()

__factory = None


def global_init(db_file: str) -> None:
    """Инициализирует подключение к базе данных и создаёт таблицы."""
    global __factory

    if __factory:
        return

    if not db_file or not db_file.strip():
        raise ValueError("Необходимо указать файл базы данных.")

    conn_str = f"sqlite:///{db_file.strip()}?check_same_thread=False"
    engine = sa.create_engine(conn_str, echo=False)
    __factory = orm.sessionmaker(bind=engine)

    from . import __all_models  # noqa: F401

    SqlAlchemyBase.metadata.create_all(engine)


def create_session() -> Session:
    """Возвращает новую SQLAlchemy-сессию."""
    if __factory is None:
        raise RuntimeError("База данных не инициализирована. Вызовите global_init().")
    return __factory()


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    """Контекстный менеджер для безопасного открытия и закрытия сессии БД."""
    session = create_session()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
