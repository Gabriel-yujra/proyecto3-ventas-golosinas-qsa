"""Módulo aislado de reglas puras para análisis de Complejidad Ciclomática de McCabe.

Contiene únicamente dos funciones puras sin operadores lógicos compuestos (and/or),
sin operadores ternarios y con un único return final por función, cumpliendo con:
- MOD-01 (calcular_total_venta):      D = 6, N = 16, E = 21, V(G) = 7
- MOD-02 (validar_y_descontar_stock): D = 5, N = 14, E = 18, V(G) = 6
"""


def calcular_total_venta(items: list) -> dict:
    """Calcula el subtotal, descuento mayorista (10% si subtotal >= Bs. 100) y total final (MOD-01).

    Implementa: RF-03, RF-04 (CU-04)
    Decisiones (D = 6, V(G) = 7):
    1. for item in items
    2.   if cantidad <= 0
    3.   elif precio <= 0
    4. if error_item != ""
    5. elif total_unidades == 0
    6. elif subtotal >= 100.0
    """
    resultado = {
        "valido": False,
        "subtotal": 0.0,
        "porcentaje_descuento": 0,
        "descuento": 0.0,
        "total": 0.0,
        "total_unidades": 0,
        "mensaje": "",
    }

    subtotal = 0.0
    total_unidades = 0
    error_item = ""

    for item in items:
        cantidad = item.get("cantidad", 0)
        precio = item.get("precio_unitario", 0.0)
        if cantidad <= 0:
            error_item = "La cantidad de cada producto debe ser mayor a cero."
        elif precio <= 0:
            error_item = "El precio unitario de cada producto debe ser mayor a cero."
        else:
            subtotal = subtotal + (cantidad * precio)
            total_unidades = total_unidades + cantidad

    if error_item != "":
        resultado["mensaje"] = error_item
    elif total_unidades == 0:
        resultado["mensaje"] = "La venta debe incluir al menos un producto."
    elif subtotal >= 100.0:
        descuento = round(subtotal * 0.10, 2)
        total = round(subtotal - descuento, 2)
        resultado["valido"] = True
        resultado["subtotal"] = round(subtotal, 2)
        resultado["porcentaje_descuento"] = 10
        resultado["descuento"] = descuento
        resultado["total"] = total
        resultado["total_unidades"] = total_unidades
        resultado["mensaje"] = "Cálculo de venta realizado con 10% de descuento por volumen."
    else:
        total = round(subtotal, 2)
        resultado["valido"] = True
        resultado["subtotal"] = total
        resultado["porcentaje_descuento"] = 0
        resultado["descuento"] = 0.0
        resultado["total"] = total
        resultado["total_unidades"] = total_unidades
        resultado["mensaje"] = "Cálculo de venta realizado correctamente."

    return resultado


def validar_y_descontar_stock(stock_actual: int, cantidad: int, producto_activo: bool) -> dict:
    """Valida si existe stock disponible para una venta y calcula el nuevo saldo (MOD-02).

    Implementa: RF-05 (CU-05)
    Decisiones (D = 5, V(G) = 6):
    1. if not producto_activo
    2. elif cantidad <= 0
    3. elif cantidad > stock_actual
    4.   if nuevo_stock == 0
    5.   elif nuevo_stock <= 5
    """
    resultado = {
        "valido": False,
        "stock_anterior": stock_actual,
        "stock_nuevo": stock_actual,
        "cantidad": cantidad,
        "estado_stock": "SIN_CAMBIO",
        "mensaje": "",
    }

    if not producto_activo:
        resultado["estado_stock"] = "INACTIVO"
        resultado["mensaje"] = "El producto se encuentra inactivo y no puede venderse."
    elif cantidad <= 0:
        resultado["mensaje"] = "La cantidad solicitada debe ser mayor a cero."
    elif cantidad > stock_actual:
        resultado["mensaje"] = "Stock insuficiente para completar la venta."
    else:
        nuevo_stock = stock_actual - cantidad
        resultado["valido"] = True
        resultado["stock_nuevo"] = nuevo_stock
        if nuevo_stock == 0:
            resultado["estado_stock"] = "AGOTADO"
            resultado["mensaje"] = "Stock actualizado. Alerta: el producto quedó agotado (0 u.)."
        elif nuevo_stock <= 5:
            resultado["estado_stock"] = "STOCK_BAJO"
            resultado["mensaje"] = "Stock actualizado. Alerta: nivel de stock bajo (<= 5 u.)."
        else:
            resultado["estado_stock"] = "NORMAL"
            resultado["mensaje"] = "Stock validado y descontado correctamente."

    return resultado
