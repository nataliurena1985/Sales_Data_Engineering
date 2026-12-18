"""Módulo de extracción (Extract).

Responsabilidad: leer datos desde fuentes (CSV/SQL) sin aplicar reglas de negocio.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy.engine import Engine


def leer_csv(path: str | Path, **kwargs) -> pd.DataFrame:
    """Lee un archivo CSV y lo devuelve como DataFrame."""
    return pd.read_csv(path, **kwargs)


def leer_tabla_sql(tabla: str, engine: Engine, schema: str = "dbo") -> pd.DataFrame:
    """Extrae una tabla completa desde SQL Server."""
    query = f"SELECT * FROM [{schema}].[{tabla}]"
    return pd.read_sql(query, con=engine)
