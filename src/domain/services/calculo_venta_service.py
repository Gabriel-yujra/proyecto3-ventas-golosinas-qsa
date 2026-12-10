from typing import List

from src.domain.services.logica_mccabe import calcular_total_venta


class CalculoVentaService:
    """Servicio de dominio para MOD-01: Cálculo de Venta (CL-04)."""

    def calcular_total_venta(self, items: List[dict]) -> dict:
        return calcular_total_venta(items)
