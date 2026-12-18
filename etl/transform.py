"""Módulo de transformación (Transform).

Responsabilidad: limpiar, normalizar y enriquecer datos.
"""

from __future__ import annotations

import pandas as pd


def normalizar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza nombres de columnas (strip + lower + underscores)."""
    out = df.copy()
    out.columns = [c.strip().lower().replace(" ", "_") for c in out.columns]
    return out


def limpiar_ventas(df: pd.DataFrame) -> pd.DataFrame:
    """Ejemplo de transformación para la tabla de hechos de ventas."""
    out = normalizar_columnas(df)
    # Eliminar duplicados exactos
    out = out.drop_duplicates()
    # Normalizar tipos comunes si existen
    if "salesdate" in out.columns:
        out["salesdate"] = pd.to_datetime(out["salesdate"], errors="coerce")
    for col in ("quantity", "salesamount", "unitprice"):
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out
