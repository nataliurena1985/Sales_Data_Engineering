import streamlit as st
from sqlalchemy import text
from database import engine

st.title("📊 Sales Data")

# Métricas con conexión directa (SIN pandas)
with engine.connect() as conn:
    ventas = conn.execute(text("SELECT COUNT(*) FROM dbo.FactSales")).scalar()
    productos = conn.execute(text("SELECT COUNT(*) FROM dbo.DimProduct")).scalar()
    tiendas = conn.execute(text("SELECT COUNT(*) FROM dbo.DimStores")).scalar()

col1, col2, col3 = st.columns(3)
col1.metric("🛒 Ventas", f"{ventas:,}")
col2.metric("📦 Productos", f"{productos:,}")
col3.metric("🏪 Tiendas", f"{tiendas:,}")