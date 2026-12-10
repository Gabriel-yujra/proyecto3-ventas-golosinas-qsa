from flask import Blueprint, current_app, jsonify, request

from src.application.use_cases.producto_use_case import ConflictError, ValidationError

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("/resumen")
def obtener_resumen():
    uc = current_app.config["PRODUCTO_USE_CASE"]
    return jsonify(uc.obtener_resumen_kpi()), 200


@api_bp.get("/productos")
def listar_productos():
    uc = current_app.config["PRODUCTO_USE_CASE"]
    termino = request.args.get("q", "")
    estado = request.args.get("estado", "TODOS")
    pagina = request.args.get("pagina", 1, type=int) or 1
    por_pagina = request.args.get("por_pagina", 20, type=int) or 20

    productos, total = uc.buscar_productos(
        termino=termino,
        estado=estado,
        pagina=pagina,
        por_pagina=por_pagina,
    )
    return (
        jsonify(
            {
                "productos": [p.to_dict() for p in productos],
                "total": total,
                "pagina": pagina,
                "por_pagina": por_pagina,
                "total_paginas": max(1, (total + por_pagina - 1) // por_pagina),
            }
        ),
        200,
    )


@api_bp.post("/productos")
def registrar_producto():
    uc = current_app.config["PRODUCTO_USE_CASE"]
    data = request.get_json(silent=True) or {}
    try:
        producto = uc.registrar_producto(
            nombre=data.get("nombre"),
            precio_raw=data.get("precio"),
            stock_raw=data.get("stock"),
        )
        return (
            jsonify(
                {
                    "mensaje": f"Producto '{producto.nombre}' registrado correctamente.",
                    "producto": producto.to_dict(),
                }
            ),
            201,
        )
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except ConflictError as exc:
        return jsonify({"error": str(exc)}), 409


@api_bp.get("/ventas")
def listar_ventas():
    uc = current_app.config["VENTA_USE_CASE"]
    limite = request.args.get("limite", 50, type=int) or 50
    ventas = uc.listar_ventas(limite=min(200, max(1, limite)))
    return jsonify({"ventas": [v.to_dict() for v in ventas]}), 200


@api_bp.post("/ventas")
def registrar_venta():
    uc = current_app.config["VENTA_USE_CASE"]
    data = request.get_json(silent=True) or {}
    items = data.get("items", [])
    try:
        resultado = uc.registrar_venta(items=items)
        return jsonify(resultado), 201
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
