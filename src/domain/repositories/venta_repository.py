from abc import ABC, abstractmethod
from typing import Callable, List

from src.domain.entities.venta import Venta


class IVentaRepository(ABC):
    """Contrato de persistencia transaccional para la entidad Venta."""

    @abstractmethod
    def registrar_venta_transaccional(
        self,
        items_solicitados: List[dict],
        validador_stock_fn: Callable[[int, int, bool], dict],
        calculador_venta_fn: Callable[[List[dict]], dict],
    ) -> dict:
        """Ejecuta validación de stock, cálculo de venta y persistencia dentro de una transacción ACID."""
        pass

    @abstractmethod
    def listar_ventas(self, limite: int = 50) -> List[Venta]:
        pass
