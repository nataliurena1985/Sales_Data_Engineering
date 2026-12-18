import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from src.database import db_configurada, get_engine
from src.demo_data import cargar_demo, demo_disponible, modo_demo_habilitado

requerir_autenticacion()
st.title("Ventas")


@st.cache_data(ttl=300)
def cargar_ventas_db():
    # SELECT * para adaptarse a la estructura real de la tabla (OrderID en vez de SalesKey)
    return pd.read_sql("SELECT TOP 1000 * FROM dbo.FactSales", get_engine())


try:
    if db_configurada():
        df = cargar_ventas_db()
        fuente = "SQL Server"
    else:
        raise RuntimeError("Sin configuración de DB")
except Exception as e:
    if modo_demo_habilitado() and demo_disponible():
        df = cargar_demo("FactSales_demo.csv")
        fuente = "modo demo (CSV)"
        st.info("Mostrando datos de demo (sin conexión a SQL Server).", icon="ℹ️")
    else:
        st.error("No se pudieron cargar las ventas.")
        st.caption(f"Detalle: {e}")
        st.stop()

# Calcular sobre columnas que realmente existen
def to_num(col):
    if col in df.columns:
        return pd.to_numeric(df[col], errors="coerce").fillna(0)
    return pd.Series(0, index=df.index)

vendido = to_num("SalesQuantity")
devuelto = to_num("ReturnQuantity")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Unidades vendidas (muestra)", f"{vendido.sum():,.0f}")
c2.metric("Devoluciones", f"{devuelto.sum():,.0f}")
c3.metric("Operaciones", f"{len(df):,}")
c4.metric("Unidades netas", f"{(vendido - devuelto).sum():,.0f}")

st.caption(f"Fuente: {fuente}")
st.subheader("Muestra de FactSales")
st.dataframe(df, use_container_width=True)
