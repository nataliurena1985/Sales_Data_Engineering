"""Funciones de carga de datos procesados (capa Load del ETL).

Este módulo centraliza la escritura de DataFrames en SQL Server.
Se separa de pipeline.py para mantener responsabilidades claras:
- extract/transform/validate: preparan los datos
- load: persiste los datos
"""

from __future__ import annotations

import pandas as pd
from sqlalchemy.engine import Engine


def cargar_dataframe(
    df: pd.DataFrame,
    table_name: str,
    engine: Engine,
    *,
    schema: str = "dbo",
    if_exists: str = "append",
    chunksize: int = 1000,
) -> int:
    """Carga un DataFrame en una tabla SQL Server.

    Args:
        df: Datos a insertar.
        table_name: Nombre de la tabla destino.
        engine: Engine de SQLAlchemy.
        schema: Esquema destino (por defecto dbo).
        if_exists: Comportamiento si la tabla existe ('append', 'replace', 'fail').
        chunksize: Tamaño de lote para la inserción.

    Returns:
        Cantidad de filas cargadas.
    """
    if df is None or df.empty:
        return 0

    df.to_sql(
        name=table_name,
        con=engine,
        schema=schema,
        if_exists=if_exists,
        index=False,
        chunksize=chunksize,
        method="multi",
    )
    return len(df)


def cargar_resultados(resultados: dict[str, pd.DataFrame], engine: Engine) -> dict[str, int]:
    """Carga múltiples tablas procesadas y devuelve un resumen de filas."""
    resumen: dict[str, int] = {}
    for tabla, df in resultados.items():
        resumen[tabla] = cargar_dataframe(df, tabla, engine)
    return resumen
