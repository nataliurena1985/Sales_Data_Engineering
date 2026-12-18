import pandas as pd
import streamlit as st
from sqlalchemy import text

from auth import logout, requerir_autenticacion
from src.database import db_configurada, get_engine
from src.demo_data import cargar_demo, demo_disponible, modo_demo_habilitado

st.set_page_config(page_title="Sales Data", page_icon="📊", layout="wide")

# Protege la app con login simple (demo para portfolio/entrevista).
requerir_autenticacion()

st.sidebar.success(f"Sesión: {st.session_state.get('usuario', '')}")
if st.sidebar.button("Cerrar sesión"):
    logout()
    st.rerun()

st.title("📊 Sales Data - Plataforma de análisis de ventas")
st.write(
    """
Este proyecto demuestra un flujo de Ingeniería de Datos aplicado a ventas:
**extracción -> transformación -> validación -> carga -> visualización**.

Usá el menú lateral (Pages) para ver métricas por ventas, productos, tiendas y canales.
"""
)


def _metricas_desde_db():
    engine = get_engine()
    with engine.connect() as conn:
        ventas = conn.execute(text("SELECT COUNT(*) FROM dbo.FactSales")).scalar() or 0
        productos = conn.execute(text("SELECT COUNT(*) FROM dbo.DimProduct")).scalar() or 0
        tiendas = conn.execute(text("SELECT COUNT(*) FROM dbo.DimStores")).scalar() or 0
    return ventas, productos, tiendas, "SQL Server"


def _metricas_demo():
    ventas = len(cargar_demo("FactSales_demo.csv"))
    productos = len(cargar_demo("DimProduct_demo.csv"))
    tiendas = len(cargar_demo("DimStores_demo.csv"))
    return ventas, productos, tiendas, "modo demo (CSV)"


origen = None
try:
    if db_configurada():
        ventas, productos, tiendas, origen = _metricas_desde_db()
    else:
        raise RuntimeError("Sin configuración de DB")
except Exception:
    if modo_demo_habilitado() and demo_disponible():
        ventas, productos, tiendas, origen = _metricas_demo()
        st.info("Mostrando datos de demo (sin conexión a SQL Server).", icon="ℹ️")
    else:
        st.warning(
            "No se pudo conectar a SQL Server y no hay datos demo disponibles. "
            "Configurá el `.env` o los Secrets de Streamlit."
        )
        st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("🛒 Ventas (FactSales)", f"{ventas:,}")
c2.metric("📦 Productos", f"{productos:,}")
c3.metric("🏪 Tiendas", f"{tiendas:,}")
st.caption(f"Fuente de datos: {origen}.")
