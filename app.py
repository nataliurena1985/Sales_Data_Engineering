import streamlit as st

from auth import logout, requerir_autenticacion
from src.database import get_engine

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

# Métricas rápidas desde SQL Server (conexión directa, sin pandas)
try:
    engine = get_engine()
    with engine.connect() as conn:
        from sqlalchemy import text

        ventas = conn.execute(text("SELECT COUNT(*) FROM dbo.FactSales")).scalar() or 0
        productos = conn.execute(text("SELECT COUNT(*) FROM dbo.DimProduct")).scalar() or 0
        tiendas = conn.execute(text("SELECT COUNT(*) FROM dbo.DimStores")).scalar() or 0

    c1, c2, c3 = st.columns(3)
    c1.metric("🛒 Ventas (FactSales)", f"{ventas:,}")
    c2.metric("📦 Productos", f"{productos:,}")
    c3.metric("🏪 Tiendas", f"{tiendas:,}")
except Exception as e:
    st.warning(
        "No se pudo conectar a SQL Server. Verificá el `.env` y la base de datos. "
        "La estructura del proyecto igual puede explorarse."
    )
    st.caption(f"Detalle técnico: {e}")
