import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from src.database import get_engine

requerir_autenticacion()
st.title("Productos")

engine = get_engine()

@st.cache_data(ttl=300)
def cargar_productos():
    return pd.read_sql("SELECT TOP 1000 * FROM dbo.DimProduct", engine)

try:
    df = cargar_productos()
    st.metric("Productos (muestra)", f"{len(df):,}")
    st.dataframe(df, use_container_width=True)
except Exception as e:
    st.error("No se pudieron cargar los productos.")
    st.caption(f"Detalle: {e}")
