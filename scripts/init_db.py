"""Inicializa el esquema SQL y carga los 500 productos semilla en PostgreSQL.

Uso desde la raíz del proyecto:
    python scripts/init_db.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.infrastructure.database.connection import get_db_config, get_db_transaction  # noqa: E402


def ejecutar_archivo_sql(ruta: Path) -> None:
    sql = ruta.read_text(encoding="utf-8")
    with get_db_transaction() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
    print(f"[OK] Ejecutado: {ruta.name}")


def main() -> None:
    cfg = get_db_config()
    print(
        f"Conectando a PostgreSQL -> host={cfg['host']}:{cfg['port']}, "
        f"db={cfg['dbname']}, user={cfg['user']}"
    )
    ejecutar_archivo_sql(ROOT / "sql" / "01_schema.sql")
    ejecutar_archivo_sql(ROOT / "sql" / "02_seed_500_productos.sql")

    with get_db_transaction() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM productos;")
            total = cur.fetchone()["total"]
    print(f"[LISTO] Base de datos inicializada. Productos registrados: {total}")


if __name__ == "__main__":
    main()
