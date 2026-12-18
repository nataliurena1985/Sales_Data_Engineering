"""Datos de demo para ejecutar la app sin conexión a SQL Server.

Permite publicar la app en Streamlit Community Cloud como portfolio.
Si hay base de datos disponible, la app la usa; si no, cae a estos CSV.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

DEMO_DIR = Path(__file__).resolve().parents[1] / "data" / "demo"


def modo_demo_habilitado() -> bool:
    # Por defecto habilitado para que el deploy en Streamlit Cloud funcione.
    # Se puede desactivar con DEMO_MODE=false si se quiere exigir DB real.
    import os

    env_val = os.getenv("DEMO_MODE")
    if env_val not in (None, ""):
        return env_val.lower() in {"1", "true", "yes", "on"}

    # Lee secrets solo si el archivo existe (evita el warning de Streamlit)
    try:
        secrets_dir = Path.home() / ".streamlit"
        project_secrets = Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml"
        if (secrets_dir / "secrets.toml").exists() or project_secrets.exists():
            return str(st.secrets.get("DEMO_MODE", "true")).lower() in {"1", "true", "yes", "on"}
    except Exception:
        pass

    # Por defecto: False (preferimos SQL Server en local).
    # En Streamlit Cloud se activa con DEMO_MODE=true en Secrets.
    return False


@st.cache_data
def cargar_demo(nombre: str) -> pd.DataFrame:
    path = DEMO_DIR / nombre
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def demo_disponible() -> bool:
    return (DEMO_DIR / "FactSales_demo.csv").exists()
