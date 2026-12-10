from typing import List, Optional, Tuple

from src.application.use_cases.producto_use_case import ConflictError
from src.domain.entities.producto import Producto
from src.domain.repositories.producto_repository import IProductoRepository
from src.infrastructure.database.connection import get_db_transaction


class PostgresProductoRepository(IProductoRepository):
    """Implementación PostgreSQL de IProductoRepository con integridad transaccional ACID."""

    def guardar(self, producto: Producto) -> Producto:
        sql = """
            INSERT INTO productos (nombre, precio, stock, activo)
            VALUES (%s, %s, %s, %s)
            RETURNING id_producto, nombre, precio, stock, activo, fecha_registro;
        """
        try:
            with get_db_transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        sql,
                        (producto.nombre, producto.precio, producto.stock, producto.activo),
                    )
                    row = cur.fetchone()
        except Exception as exc:
            pgcode = getattr(exc, "pgcode", None) or getattr(exc, "sqlstate", None)
            if pgcode == "23505":
                raise ConflictError(
                    f"Ya existe un producto registrado con el nombre '{producto.nombre}'."
                ) from exc
            raise

        return Producto(
            id_producto=row["id_producto"],
            nombre=row["nombre"],
            precio=float(row["precio"]),
            stock=int(row["stock"]),
            activo=bool(row["activo"]),
            fecha_registro=row["fecha_registro"],
        )

    def buscar_por_nombre(
        self,
        termino: str = "",
        estado: str = "TODOS",
        pagina: int = 1,
        por_pagina: int = 20,
    ) -> Tuple[List[Producto], int]:
        condiciones = ["activo = TRUE"]
        params = []

        if termino:
            condiciones.append("LOWER(nombre) LIKE LOWER(%s)")
            params.append(f"%{termino}%")

        if estado == "NORMAL":
            condiciones.append("stock > 5")
        elif estado == "STOCK_BAJO":
            condiciones.append("stock > 0 AND stock <= 5")
        elif estado == "AGOTADO":
            condiciones.append("stock = 0")

        where_sql = " AND ".join(condiciones)
        offset = (pagina - 1) * por_pagina

        count_sql = f"SELECT COUNT(*) AS total FROM productos WHERE {where_sql};"
        data_sql = f"""
            SELECT id_producto, nombre, precio, stock, activo, fecha_registro
            FROM productos
            WHERE {where_sql}
            ORDER BY id_producto DESC
            LIMIT %s OFFSET %s;
        """

        with get_db_transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(count_sql, tuple(params))
                total = int(cur.fetchone()["total"])

                cur.execute(data_sql, tuple(params + [por_pagina, offset]))
                rows = cur.fetchall()

        productos = [
            Producto(
                id_producto=r["id_producto"],
                nombre=r["nombre"],
                precio=float(r["precio"]),
                stock=int(r["stock"]),
                activo=bool(r["activo"]),
                fecha_registro=r["fecha_registro"],
            )
            for r in rows
        ]
        return productos, total

    def obtener_por_id(self, id_producto: int) -> Optional[Producto]:
        sql = """
            SELECT id_producto, nombre, precio, stock, activo, fecha_registro
            FROM productos
            WHERE id_producto = %s;
        """
        with get_db_transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (id_producto,))
                row = cur.fetchone()
        if not row:
            return None
        return Producto(
            id_producto=row["id_producto"],
            nombre=row["nombre"],
            precio=float(row["precio"]),
            stock=int(row["stock"]),
            activo=bool(row["activo"]),
            fecha_registro=row["fecha_registro"],
        )

    def obtener_resumen_kpi(self) -> dict:
        sql_prod = """
            SELECT
                COUNT(*) FILTER (WHERE activo = TRUE) AS total_productos,
                COUNT(*) FILTER (WHERE activo = TRUE AND stock > 5) AS stock_normal,
                COUNT(*) FILTER (WHERE activo = TRUE AND stock > 0 AND stock <= 5) AS stock_bajo,
                COUNT(*) FILTER (WHERE activo = TRUE AND stock = 0) AS agotados
            FROM productos;
        """
        sql_ventas = """
            SELECT
                COUNT(*) AS total_ventas,
                COALESCE(SUM(total), 0) AS monto_total_ventas
            FROM ventas;
        """
        with get_db_transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(sql_prod)
                p_row = cur.fetchone()
                cur.execute(sql_ventas)
                v_row = cur.fetchone()

        return {
            "total_productos": int(p_row["total_productos"]),
            "stock_normal": int(p_row["stock_normal"]),
            "stock_bajo": int(p_row["stock_bajo"]),
            "agotados": int(p_row["agotados"]),
            "total_ventas": int(v_row["total_ventas"]),
            "monto_total_ventas": round(float(v_row["monto_total_ventas"]), 2),
        }
