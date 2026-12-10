from typing import List

from src.application.use_cases.producto_use_case import ValidationError
from src.domain.entities.venta import Venta
from src.domain.repositories.venta_repository import IVentaRepository
from src.domain.services.calculo_venta_service import CalculoVentaService
from src.domain.services.validacion_stock_service import ValidacionStockService


class VentaUseCase:
    """Caso de uso para registrar ventas coordinando MOD-01, MOD-02 y persistencia ACID (CU-03, CL-07)."""

    def __init__(
        self,
        venta_repo: IVentaRepository,
        calculo_service: CalculoVentaService,
        stock_service: ValidacionStockService,
    ):
        self._venta_repo = venta_repo
        self._calculo_service = calculo_service
        self._stock_service = stock_service

    def registrar_venta(self, items: List[dict]) -> dict:
        if not isinstance(items, list) or len(items) == 0:
            raise ValidationError("La venta debe incluir al menos un producto.")

        # Consolidar ítems repetidos del mismo producto manteniendo orden
        consolidados = []
        por_id = {}
        for item in items:
            try:
                id_prod = int(item.get("id_producto"))
                cant = int(item.get("cantidad"))
            except (TypeError, ValueError):
                raise ValidationError("Cada ítem de venta debe tener id_producto y cantidad enteros.")

            if id_prod in por_id:
                por_id[id_prod]["cantidad"] += cant
            else:
                entrada = {"id_producto": id_prod, "cantidad": cant}
                por_id[id_prod] = entrada
                consolidados.append(entrada)

        return self._venta_repo.registrar_venta_transaccional(
            items_solicitados=consolidados,
            validador_stock_fn=self._stock_service.validar_y_descontar_stock,
            calculador_venta_fn=self._calculo_service.calcular_total_venta,
        )

    def listar_ventas(self, limite: int = 50) -> List[Venta]:
        return self._venta_repo.listar_ventas(limite=limite)
