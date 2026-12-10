from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from src.domain.entities.producto import Producto


class IProductoRepository(ABC):
    """Contrato de persistencia para la entidad Producto (Inversión de Dependencias)."""

    @abstractmethod
    def guardar(self, producto: Producto) -> Producto:
        pass

    @abstractmethod
    def buscar_por_nombre(
        self,
        termino: str = "",
        estado: str = "TODOS",
        pagina: int = 1,
        por_pagina: int = 20,
    ) -> Tuple[List[Producto], int]:
        pass

    @abstractmethod
    def obtener_por_id(self, id_producto: int) -> Optional[Producto]:
        pass

    @abstractmethod
    def obtener_resumen_kpi(self) -> dict:
        pass
