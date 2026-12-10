from src.domain.services.logica_mccabe import validar_y_descontar_stock


class ValidacionStockService:
    """Servicio de dominio para MOD-02: Validación y Descuento de Stock (CL-05)."""

    def validar_y_descontar_stock(
        self, stock_actual: int, cantidad: int, producto_activo: bool = True
    ) -> dict:
        return validar_y_descontar_stock(stock_actual, cantidad, producto_activo)
