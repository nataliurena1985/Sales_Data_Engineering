"""Pipeline ETL principal.

Orquesta los pasos: Extract -> Transform -> Validate -> Resultado -> Load.
Diseñado para ser simple de explicar en entrevista y fácil de extender.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy.engine import Engine

from etl.extract import leer_csv, leer_tabla_sql
from etl.resultado import preparar_resultados
from etl.transform import limpiar_ventas
from etl.validation import validar_ventas
from src.load import cargar_resultados


def ejecutar_pipeline_desde_csv(
    ruta_ventas: str | Path,
    engine: Engine | None = None,
    *,
    cargar_en_db: bool = False,
) -> dict:
    """Ejecuta el pipeline leyendo la tabla de hechos desde un CSV.

    Si `cargar_en_db` es True y se provee `engine`, carga los resultados en SQL Server.
    """
    ventas_raw = leer_csv(ruta_ventas)
    ventas = limpiar_ventas(ventas_raw)
    reporte_calidad = validar_ventas(ventas)
    resultados = preparar_resultados({"fact_sales": ventas})

    resumen_carga = {}
    if cargar_en_db and engine is not None:
        resumen_carga = cargar_resultados(resultados, engine)

    return {
        "filas_extraidas": len(ventas_raw),
        "filas_transformadas": len(ventas),
        "calidad": reporte_calidad,
        "tablas_resultado": list(resultados.keys()),
        "resumen_carga": resumen_carga,
        "resultados": resultados,
    }


def ejecutar_pipeline_desde_sql(engine: Engine, *, cargar_en_db: bool = False) -> dict:
    """Ejecuta el pipeline leyendo la tabla de hechos desde SQL Server."""
    ventas_raw = leer_tabla_sql("FactSales", engine)
    ventas = limpiar_ventas(ventas_raw)
    reporte_calidad = validar_ventas(ventas)
    resultados = preparar_resultados({"fact_sales": ventas})

    resumen_carga = {}
    if cargar_en_db:
        resumen_carga = cargar_resultados(resultados, engine)

    return {
        "filas_extraidas": len(ventas_raw),
        "filas_transformadas": len(ventas),
        "calidad": reporte_calidad,
        "tablas_resultado": list(resultados.keys()),
        "resumen_carga": resumen_carga,
        "resultados": resultados,
    }
