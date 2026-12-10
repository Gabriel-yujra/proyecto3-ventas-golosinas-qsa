import time
from flask import Flask, g, jsonify

from src.application.use_cases.producto_use_case import ProductoUseCase
from src.application.use_cases.venta_use_case import VentaUseCase
from src.domain.services.calculo_venta_service import CalculoVentaService
from src.domain.services.validacion_stock_service import ValidacionStockService
from src.infrastructure.database.postgres_producto_repository import PostgresProductoRepository
from src.infrastructure.database.postgres_venta_repository import PostgresVentaRepository
from src.presentation.routes.api_routes import api_bp
from src.presentation.routes.web_routes import web_bp


def create_app(producto_repo=None, venta_repo=None) -> Flask:
    """Factory Flask con inyección de dependencias (Arquitectura Limpia) y medición RNF-02."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    p_repo = producto_repo or PostgresProductoRepository()
    v_repo = venta_repo or PostgresVentaRepository()
    calculo_service = CalculoVentaService()
    stock_service = ValidacionStockService()

    app.config["PRODUCTO_USE_CASE"] = ProductoUseCase(p_repo)
    app.config["VENTA_USE_CASE"] = VentaUseCase(v_repo, calculo_service, stock_service)

    # Middleware RNF-02: mide el tiempo real de cada petición (< 2000 ms)
    @app.before_request
    def _iniciar_temporizador():
        g.inicio_request = time.perf_counter()

    @app.after_request
    def _adjuntar_tiempo_respuesta(response):
        inicio = getattr(g, "inicio_request", None)
        if inicio is not None:
            duracion_ms = (time.perf_counter() - inicio) * 1000.0
            response.headers["X-Response-Time-Ms"] = f"{duracion_ms:.2f}"
        return response

    @app.errorhandler(500)
    def _error_interno(exc):
        return (
            jsonify(
                {
                    "error": (
                        "Error de conexión o ejecución en PostgreSQL. "
                        "Verifique que el servicio esté activo y el archivo .env configurado."
                    ),
                    "detalle": str(exc),
                }
            ),
            500,
        )

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)
    return app
