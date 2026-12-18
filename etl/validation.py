"""Módulo de validación (Validation).

Responsabilidad: controles de calidad de datos antes de la carga.
Soporta dos esquemas:
- Real (SQL Server): OrderID, DateKey, channelKey, StoreKey, ProductKey, SalesQuantity, ReturnQuantity
- Demo (CSV): SalesKey, DateKey, ProductKey, StoreKey, SalesAmount
"""

from __future__ import annotations

import pandas as pd


REQUERIDAS_REAL = {"orderid", "datekey", "channelkey", "storekey", "productkey", "salesquantity"}
REQUERIDAS_DEMO = {"saleskey", "datekey", "productkey", "storekey", "salesamount"}


def validar_ventas(df: pd.DataFrame) -> dict:
    """Ejecuta validaciones básicas sobre la tabla de ventas.

    Detecta automáticamente el esquema (real o demo) para no generar falsos positivos.
    """
    presentes = set(str(c).strip().lower() for c in df.columns) if df is not None else set()

    if REQUERIDAS_REAL.issubset(presentes):
        esquema = "real (SQL Server)"
        requeridas = REQUERIDAS_REAL
    elif REQUERIDAS_DEMO.issubset(presentes):
        esquema = "demo (CSV)"
        requeridas = REQUERIDAS_DEMO
    else:
        esquema = "desconocido"
        # Usamos la intersección mínima común para reportar algo útil
        requeridas = {"datekey", "productkey", "storekey"}

    return {
        "filas": int(len(df)) if df is not None else 0,
        "duplicados": int(df.duplicated().sum()) if df is not None and not df.empty else 0,
        "nulos_por_columna": df.isna().sum().to_dict() if df is not None and not df.empty else {},
        "faltan_columnas": sorted(list(requeridas - presentes)),
        "esquema_detectado": esquema,
        "columnas_analizadas": list(df.columns) if df is not None else [],
    }
