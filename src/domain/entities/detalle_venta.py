from dataclasses import dataclass
from typing import Optional


@dataclass
class DetalleVenta:
    """Entidad de dominio que representa una línea de producto dentro de una venta (CL-03)."""

    id_producto: int
    cantidad: int
    precio_unitario: float
    subtotal: float
    nombre_producto: str = ""
    id_detalle: Optional[int] = None
    id_venta: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "id_detalle": self.id_detalle,
            "id_venta": self.id_venta,
            "id_producto": self.id_producto,
            "nombre_producto": self.nombre_producto,
            "cantidad": int(self.cantidad),
            "precio_unitario": round(float(self.precio_unitario), 2),
            "subtotal": round(float(self.subtotal), 2),
        }
