from typing import Callable, List

from src.application.use_cases.producto_use_case import ValidationError
from src.domain.entities.detalle_venta import DetalleVenta
from src.domain.entities.venta import Venta
from src.domain.repositories.venta_repository import IVentaRepository
from src.infrastructure.database.connection import get_db_transaction


class PostgresVentaRepository(IVentaRepository):
    """Persistencia transaccional ACID de ventas con bloqueos pesimistas SELECT ... FOR UPDATE."""

    def registrar_venta_transaccional(
        self,
        items_solicitados: List[dict],
        validador_stock_fn: Callable[[int, int, bool], dict],
        calculador_venta_fn: Callable[[List[dict]], dict],
    ) -> dict:
        with get_db_transaction() as conn:
            with conn.cursor() as cur:
                items_para_calculo = []
                actualizaciones_stock = []
                alertas_stock = []

                # 1. Bloquear filas y validar stock de TODOS los ítems (MOD-02)
                for item in items_solicitados:
                    id_prod = item["id_producto"]
                    cantidad = item["cantidad"]

                    cur.execute(
                        """
                        SELECT id_producto, nombre, precio, stock, activo
                        FROM productos
                        WHERE id_producto = %s
                        FOR UPDATE;
                        """,
                        (id_prod,),
                    )
                    prod = cur.fetchone()
                    if not prod:
                        raise ValidationError(
                            f"El producto con ID {id_prod} no existe en el catálogo."
                        )

                    res_stock = validador_stock_fn(
                        int(prod["stock"]),
                        int(cantidad),
                        bool(prod["activo"]),
                    )
                    if not res_stock["valido"]:
                        raise ValidationError(
                            f"{prod['nombre']}: {res_stock['mensaje']} "
                            f"(Disponible: {prod['stock']} u., Solicitado: {cantidad} u.)"
                        )

                    precio_unit = float(prod["precio"])
                    items_para_calculo.append(
                        {
                            "id_producto": id_prod,
                            "nombre": prod["nombre"],
                            "cantidad": cantidad,
                            "precio_unitario": precio_unit,
                        }
                    )
                    actualizaciones_stock.append(
                        (res_stock["stock_nuevo"], id_prod)
                    )
                    if res_stock["estado_stock"] in ("AGOTADO", "STOCK_BAJO"):
                        alertas_stock.append(
                            {
                                "producto": prod["nombre"],
                                "estado": res_stock["estado_stock"],
                                "stock_nuevo": res_stock["stock_nuevo"],
                                "mensaje": res_stock["mensaje"],
                            }
                        )

                # 2. Calcular totales y descuentos (MOD-01)
                res_calculo = calculador_venta_fn(items_para_calculo)
                if not res_calculo["valido"]:
                    raise ValidationError(res_calculo["mensaje"])

                # 3. Insertar cabecera de venta
                cur.execute(
                    """
                    INSERT INTO ventas (subtotal, porcentaje_descuento, descuento, total, total_unidades)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_venta, fecha;
                    """,
                    (
                        res_calculo["subtotal"],
                        res_calculo["porcentaje_descuento"],
                        res_calculo["descuento"],
                        res_calculo["total"],
                        res_calculo["total_unidades"],
                    ),
                )
                venta_row = cur.fetchone()
                id_venta = venta_row["id_venta"]

                # 4. Insertar detalles y descontar stock dentro de la misma transacción ACID
                detalles_entidades = []
                for idx, item_calc in enumerate(items_para_calculo):
                    sub_linea = round(
                        item_calc["cantidad"] * item_calc["precio_unitario"], 2
                    )
                    cur.execute(
                        """
                        INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id_detalle;
                        """,
                        (
                            id_venta,
                            item_calc["id_producto"],
                            item_calc["cantidad"],
                            item_calc["precio_unitario"],
                            sub_linea,
                        ),
                    )
                    det_row = cur.fetchone()
                    nuevo_stock, prod_id = actualizaciones_stock[idx]
                    cur.execute(
                        "UPDATE productos SET stock = %s WHERE id_producto = %s;",
                        (nuevo_stock, prod_id),
                    )
                    detalles_entidades.append(
                        DetalleVenta(
                            id_detalle=det_row["id_detalle"],
                            id_venta=id_venta,
                            id_producto=item_calc["id_producto"],
                            nombre_producto=item_calc["nombre"],
                            cantidad=item_calc["cantidad"],
                            precio_unitario=item_calc["precio_unitario"],
                            subtotal=sub_linea,
                        )
                    )

        venta = Venta(
            id_venta=id_venta,
            fecha=venta_row["fecha"],
            subtotal=res_calculo["subtotal"],
            porcentaje_descuento=res_calculo["porcentaje_descuento"],
            descuento=res_calculo["descuento"],
            total=res_calculo["total"],
            total_unidades=res_calculo["total_unidades"],
            detalles=detalles_entidades,
        )
        return {
            "venta": venta.to_dict(),
            "mensaje": res_calculo["mensaje"],
            "alertas_stock": alertas_stock,
        }

    def listar_ventas(self, limite: int = 50) -> List[Venta]:
        with get_db_transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id_venta, fecha, subtotal, porcentaje_descuento, descuento, total, total_unidades
                    FROM ventas
                    ORDER BY id_venta DESC
                    LIMIT %s;
                    """,
                    (limite,),
                )
                ventas_rows = cur.fetchall()
                if not ventas_rows:
                    return []

                ids = [r["id_venta"] for r in ventas_rows]
                cur.execute(
                    """
                    SELECT d.id_detalle, d.id_venta, d.id_producto, p.nombre AS nombre_producto,
                           d.cantidad, d.precio_unitario, d.subtotal
                    FROM detalle_ventas d
                    INNER JOIN productos p ON p.id_producto = d.id_producto
                    WHERE d.id_venta = ANY(%s)
                    ORDER BY d.id_detalle ASC;
                    """,
                    (ids,),
                )
                detalles_rows = cur.fetchall()

        detalles_por_venta = {}
        for d in detalles_rows:
            detalles_por_venta.setdefault(d["id_venta"], []).append(
                DetalleVenta(
                    id_detalle=d["id_detalle"],
                    id_venta=d["id_venta"],
                    id_producto=d["id_producto"],
                    nombre_producto=d["nombre_producto"],
                    cantidad=int(d["cantidad"]),
                    precio_unitario=float(d["precio_unitario"]),
                    subtotal=float(d["subtotal"]),
                )
            )

        return [
            Venta(
                id_venta=r["id_venta"],
                fecha=r["fecha"],
                subtotal=float(r["subtotal"]),
                porcentaje_descuento=int(r["porcentaje_descuento"]),
                descuento=float(r["descuento"]),
                total=float(r["total"]),
                total_unidades=int(r["total_unidades"]),
                detalles=detalles_por_venta.get(r["id_venta"], []),
            )
            for r in ventas_rows
        ]
