from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Producto:
    """Entidad de dominio que representa una golosina del catálogo (CL-01)."""

    nombre: str
    precio: float
    stock: int
    activo: bool = True
    id_producto: Optional[int] = None
    fecha_registro: Optional[datetime] = None

    def obtener_estado_stock(self) -> str:
        if not self.activo:
            return "INACTIVO"
        if self.stock == 0:
            return "AGOTADO"
        if self.stock <= 5:
            return "STOCK_BAJO"
        return "NORMAL"

    def to_dict(self) -> dict:
        return {
            "id_producto": self.id_producto,
            "nombre": self.nombre,
            "precio": round(float(self.precio), 2),
            "stock": int(self.stock),
            "activo": bool(self.activo),
            "estado_stock": self.obtener_estado_stock(),
            "fecha_registro": (
                self.fecha_registro.strftime("%d/%m/%Y %H:%M:%S")
                if self.fecha_registro
                else None
            ),
        }
