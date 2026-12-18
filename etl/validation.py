"""Módulo de validación (Validation).

Responsabilidad: controles de calidad de datos antes de la carga.
"""

from __future__ import annotations

import pandas as pd


def validar_ventas(df: pd.DataFrame) -> dict:
    """Ejecuta validaciones básicas sobre la tabla de ventas.

    Devuelve un reporte simple que puede mostrarse en la UI o loguearse.
    """
    columnas_requeridas = {"saleskey", "datekey", "productkey", "storekey", "salesamount"}
    presentes = set(df.columns.str.lower()) if not df.empty else set()

    return {
        "filas": int(len(df)),
        "duplicados": int(df.duplicated().sum()) if not df.empty else 0,
        "nulos_por_columna": df.isna().sum().to_dict() if not df.empty else {},
        "faltan_columnas": sorted(list(columnas_requeridas - presentes)),
    }
