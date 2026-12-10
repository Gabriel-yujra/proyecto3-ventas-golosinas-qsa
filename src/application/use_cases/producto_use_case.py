from typing import List, Tuple

from src.domain.entities.producto import Producto
from src.domain.repositories.producto_repository import IProductoRepository


class ValidationError(Exception):
    """Error de validación de datos de entrada (HTTP 400)."""


class ConflictError(Exception):
    """Error de conflicto por unicidad/duplicado (HTTP 409)."""


class ProductoUseCase:
    """Caso de uso de gestión del catálogo de golosinas (CU-01 y CU-02, CL-06)."""

    def __init__(self, repo: IProductoRepository):
        self._repo = repo

    def registrar_producto(self, nombre: str, precio_raw, stock_raw) -> Producto:
        if nombre is None or not isinstance(nombre, str):
            raise ValidationError("El nombre del producto es obligatorio.")

        nombre_limpio = nombre.strip()
        if len(nombre_limpio) == 0:
            raise ValidationError("El nombre del producto no puede estar vacío ni contener solo espacios.")
        if len(nombre_limpio) > 120:
            raise ValidationError("El nombre del producto no debe superar los 120 caracteres.")

        try:
            precio = round(float(precio_raw), 2)
        except (TypeError, ValueError):
            raise ValidationError("El precio debe ser un valor numérico válido en Bs.")

        if precio <= 0:
            raise ValidationError("El precio unitario debe ser mayor a Bs. 0.00.")
        if precio > 99999.99:
            raise ValidationError("El precio unitario supera el máximo permitido (Bs. 99,999.99).")

        try:
            if isinstance(stock_raw, bool) or (isinstance(stock_raw, str) and "." in stock_raw):
                raise ValueError()
            stock = int(stock_raw)
        except (TypeError, ValueError):
            raise ValidationError("El stock inicial debe ser un número entero válido.")

        if stock < 0:
            raise ValidationError("El stock inicial no puede ser negativo.")

        nuevo = Producto(nombre=nombre_limpio, precio=precio, stock=stock, activo=True)
        return self._repo.guardar(nuevo)

    def buscar_productos(
        self,
        termino: str = "",
        estado: str = "TODOS",
        pagina: int = 1,
        por_pagina: int = 20,
    ) -> Tuple[List[Producto], int]:
        pagina = max(1, int(pagina))
        por_pagina = min(100, max(1, int(por_pagina)))
        return self._repo.buscar_por_nombre(
            termino=(termino or "").strip(),
            estado=(estado or "TODOS").upper(),
            pagina=pagina,
            por_pagina=por_pagina,
        )

    def obtener_resumen_kpi(self) -> dict:
        return self._repo.obtener_resumen_kpi()
