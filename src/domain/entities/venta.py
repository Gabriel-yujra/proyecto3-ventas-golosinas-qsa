from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from src.domain.entities.detalle_venta import DetalleVenta


@dataclass
class Venta:
    """Entidad de dominio que representa una transacción de venta confirmada (CL-02)."""

    subtotal: float
    porcentaje_descuento: int
    descuento: float
    total: float
    total_unidades: int
    detalles: List[DetalleVenta] = field(default_factory=list)
    id_venta: Optional[int] = None
    fecha: Optional[datetime] = None

    def agregar_detalle(self, detalle: DetalleVenta) -> None:
        self.detalles.append(detalle)

    def to_dict(self) -> dict:
        return {
            "id_venta": self.id_venta,
            "fecha": (
                self.fecha.strftime("%d/%m/%Y %H:%M:%S")
                if self.fecha
                else None
            ),
            "subtotal": round(float(self.subtotal), 2),
            "porcentaje_descuento": int(self.porcentaje_descuento),
            "descuento": round(float(self.descuento), 2),
            "total": round(float(self.total), 2),
            "total_unidades": int(self.total_unidades),
            "detalles": [d.to_dict() for d in self.detalles],
        }
