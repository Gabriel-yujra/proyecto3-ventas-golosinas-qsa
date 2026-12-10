"""Pruebas unitarias de Caja Blanca (Caminos Básicos y Complejidad Ciclomática de McCabe)
para los módulos aislados en src/domain/services/logica_mccabe.py.
"""
import ast
from pathlib import Path

import pytest

from src.domain.services.logica_mccabe import (
    calcular_total_venta,
    validar_y_descontar_stock,
)

RUTA_MODULO = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "domain"
    / "services"
    / "logica_mccabe.py"
)


def _contar_decisiones_ast(func_node: ast.FunctionDef) -> int:
    decisiones = 0
    for nodo in ast.walk(func_node):
        if isinstance(nodo, (ast.If, ast.For, ast.While)):
            decisiones += 1
    return decisiones


def test_auditoria_estructural_ast_sin_operadores_compuestos():
    """Verifica que ambas funciones tengan 0 operadores and/or, 0 ternarios y 1 único return."""
    arbol = ast.parse(RUTA_MODULO.read_text(encoding="utf-8"))
    funciones = {
        n.name: n for n in arbol.body if isinstance(n, ast.FunctionDef)
    }
    assert set(funciones.keys()) == {
        "calcular_total_venta",
        "validar_y_descontar_stock",
    }

    for nombre, fn in funciones.items():
        bool_ops = [n for n in ast.walk(fn) if isinstance(n, ast.BoolOp)]
        ternarios = [n for n in ast.walk(fn) if isinstance(n, ast.IfExp)]
        returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
        assert len(bool_ops) == 0, f"{nombre} no debe usar and/or compuestos."
        assert len(ternarios) == 0, f"{nombre} no debe usar operadores ternarios."
        assert len(returns) == 1, f"{nombre} debe tener un único return final."


def test_complejidad_ciclomatica_exacta_mod01_y_mod02():
    """Confirma D+1 exacto: MOD-01 V(G)=7 (D=6) y MOD-02 V(G)=6 (D=5)."""
    arbol = ast.parse(RUTA_MODULO.read_text(encoding="utf-8"))
    funciones = {
        n.name: n for n in arbol.body if isinstance(n, ast.FunctionDef)
    }

    d_mod01 = _contar_decisiones_ast(funciones["calcular_total_venta"])
    d_mod02 = _contar_decisiones_ast(funciones["validar_y_descontar_stock"])

    assert d_mod01 == 6
    assert d_mod01 + 1 == 7  # V(G) = 7
    assert d_mod02 == 5
    assert d_mod02 + 1 == 6  # V(G) = 6


# -------------------- CB-M1: MOD-01 calcular_total_venta (7 caminos) --------------------
@pytest.mark.parametrize(
    "items, esperado_valido, esperado_pct, esperado_total",
    [
        # Camino 1: Lista vacía (0 iteraciones)
        ([], False, 0, 0.0),
        # Camino 2: Ítem con cantidad <= 0
        ([{"cantidad": 0, "precio_unitario": 5.0}], False, 0, 0.0),
        # Camino 2 (frontera negativa)
        ([{"cantidad": -3, "precio_unitario": 5.0}], False, 0, 0.0),
        # Camino 3: Ítem con precio <= 0
        ([{"cantidad": 2, "precio_unitario": 0.0}], False, 0, 0.0),
        # Camino 4: 1 ítem válido sin descuento (subtotal < 100)
        ([{"cantidad": 3, "precio_unitario": 5.0}], True, 0, 15.0),
        # Camino 5: 1 ítem válido con 10% descuento (subtotal >= 100)
        ([{"cantidad": 25, "precio_unitario": 6.0}], True, 10, 135.0),
        # Camino 5 (frontera exacta Bs. 100.00)
        ([{"cantidad": 10, "precio_unitario": 10.0}], True, 10, 90.0),
        # Camino 6: Múltiples ítems válidos sin descuento (ciclo 2+ veces)
        (
            [
                {"cantidad": 3, "precio_unitario": 5.0},
                {"cantidad": 4, "precio_unitario": 2.5},
            ],
            True,
            0,
            25.0,
        ),
        # Camino 7: Múltiples ítems válidos que juntos alcanzan descuento 10%
        (
            [
                {"cantidad": 10, "precio_unitario": 6.0},
                {"cantidad": 8, "precio_unitario": 5.0},
            ],
            True,
            10,
            90.0,
        ),
    ],
)
def test_cb_m1_caminos_independientes_calculo_venta(
    items, esperado_valido, esperado_pct, esperado_total
):
    res = calcular_total_venta(items)
    assert res["valido"] is esperado_valido
    assert res["porcentaje_descuento"] == esperado_pct
    assert res["total"] == esperado_total


# -------------------- CB-M2: MOD-02 validar_y_descontar_stock (6 caminos) --------------------
@pytest.mark.parametrize(
    "stock_actual, cantidad, activo, esp_valido, esp_nuevo, esp_estado",
    [
        # Camino 1: Producto inactivo
        (10, 2, False, False, 10, "INACTIVO"),
        # Camino 2: Cantidad <= 0
        (10, 0, True, False, 10, "SIN_CAMBIO"),
        # Camino 2 (frontera negativa)
        (10, -4, True, False, 10, "SIN_CAMBIO"),
        # Camino 3: Stock insuficiente (cantidad > stock_actual)
        (5, 10, True, False, 5, "SIN_CAMBIO"),
        # Camino 4: Venta exacta que deja stock en 0 (AGOTADO)
        (5, 5, True, True, 0, "AGOTADO"),
        # Camino 5: Venta que deja stock <= 5 (STOCK_BAJO)
        (8, 5, True, True, 3, "STOCK_BAJO"),
        # Camino 5 (frontera exacta stock_nuevo == 5)
        (10, 5, True, True, 5, "STOCK_BAJO"),
        # Camino 6: Venta que deja stock > 5 (NORMAL)
        (40, 6, True, True, 34, "NORMAL"),
    ],
)
def test_cb_m2_caminos_independientes_validacion_stock(
    stock_actual, cantidad, activo, esp_valido, esp_nuevo, esp_estado
):
    res = validar_y_descontar_stock(stock_actual, cantidad, activo)
    assert res["valido"] is esp_valido
    assert res["stock_nuevo"] == esp_nuevo
    assert res["estado_stock"] == esp_estado
