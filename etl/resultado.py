"""Consolidación de resultados del proceso ETL.

Genera tablas/indicadores listos para consumo por el dashboard (capa Gold simple).
"""

from __future__ import annotations

import pandas as pd


def preparar_resultados(tablas: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Recibe tablas transformadas y devuelve datasets listos para análisis."""
    resultados: dict[str, pd.DataFrame] = {}

    ventas = tablas.get("fact_sales")
    if ventas is None or ventas.empty:
        return resultados

    df = ventas.copy()
    # Asegurar tipos numéricos
    for col in ("salesamount", "quantity"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # KPI general
    resultados["kpi_ventas"] = pd.DataFrame(
        [
            {
                "total_ventas": float(df["salesamount"].sum()) if "salesamount" in df else 0.0,
                "cantidad_operaciones": int(len(df)),
                "ticket_promedio": float(df["salesamount"].mean()) if "salesamount" in df else 0.0,
            }
        ]
    )

    # Ventas por producto / tienda / canal si existen las claves
    if "productkey" in df.columns and "salesamount" in df.columns:
        resultados["ventas_por_producto"] = (
            df.groupby("productkey", as_index=False)["salesamount"].sum().sort_values("salesamount", ascending=False)
        )
    if "storekey" in df.columns and "salesamount" in df.columns:
        resultados["ventas_por_tienda"] = (
            df.groupby("storekey", as_index=False)["salesamount"].sum().sort_values("salesamount", ascending=False)
        )
    if "channelkey" in df.columns and "salesamount" in df.columns:
        resultados["ventas_por_canal"] = (
            df.groupby("channelkey", as_index=False)["salesamount"].sum().sort_values("salesamount", ascending=False)
        )

    return resultados
