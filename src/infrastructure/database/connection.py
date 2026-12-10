import os
from contextlib import contextmanager

from dotenv import load_dotenv

load_dotenv()

# Detección automática del driver PostgreSQL instalado (prioriza psycopg v3, compatible con Python 3.14.4)
_DRIVER = None
try:
    import psycopg
    from psycopg.rows import dict_row

    _DRIVER = "psycopg3"
except ImportError:
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor

        _DRIVER = "psycopg2"
    except ImportError:
        _DRIVER = None


def get_db_config() -> dict:
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
        "dbname": os.getenv("DB_NAME", "golosinas_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "postgres"),
    }


def get_connection():
    """Abre una conexión a PostgreSQL configurada con cursores tipo diccionario."""
    cfg = get_db_config()
    if _DRIVER == "psycopg3":
        return psycopg.connect(
            host=cfg["host"],
            port=cfg["port"],
            dbname=cfg["dbname"],
            user=cfg["user"],
            password=cfg["password"],
            row_factory=dict_row,
            autocommit=False,
        )
    if _DRIVER == "psycopg2":
        conn = psycopg2.connect(
            host=cfg["host"],
            port=cfg["port"],
            dbname=cfg["dbname"],
            user=cfg["user"],
            password=cfg["password"],
            cursor_factory=RealDictCursor,
        )
        conn.autocommit = False
        return conn
    raise RuntimeError(
        "No se encontró driver de PostgreSQL. Instale 'psycopg[binary]' o 'psycopg2-binary'."
    )


@contextmanager
def get_db_transaction():
    """Administrador de contexto transaccional ACID (COMMIT automático o ROLLBACK ante error)."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
