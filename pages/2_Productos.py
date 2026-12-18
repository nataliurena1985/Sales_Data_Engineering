import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from src.database import db_configurada, get_engine
from src.demo_data import cargar_demo, demo_disponible, modo_demo_habilitado

requerir_autenticacion()
st.title("Productos")


@st.cache_data(ttl=300)
def cargar_productos_db():
    return pd.read_sql("SELECT TOP 1000 * FROM dbo.DimProduct", get_engine())


try:
    if db_configurada():
        df = cargar_productos_db()
        fuente = "SQL Server"
    else:
        raise RuntimeError("Sin configuración de DB")
except Exception:
    if modo_demo_habilitado() and demo_disponible():
        df = cargar_demo("DimProduct_demo.csv")
        fuente = "modo demo (CSV)"
        st.info("Mostrando datos de demo (sin conexión a SQL Server).", icon="ℹ️")
    else:
        st.error("No se pudieron cargar los productos.")
        st.stop()

st.metric("Productos (muestra)", f"{len(df):,}")
st.caption(f"Fuente: {fuente}")
st.dataframe(df, use_container_width=True)
