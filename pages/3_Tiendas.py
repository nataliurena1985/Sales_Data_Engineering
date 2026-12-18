import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from src.database import get_engine

requerir_autenticacion()
st.title("Tiendas")

engine = get_engine()

@st.cache_data(ttl=300)
def cargar_tiendas():
    return pd.read_sql("SELECT TOP 1000 * FROM dbo.DimStores", engine)

try:
    df = cargar_tiendas()
    st.metric("Tiendas (muestra)", f"{len(df):,}")
    st.dataframe(df, use_container_width=True)
except Exception as e:
    st.error("No se pudieron cargar las tiendas.")
    st.caption(f"Detalle: {e}")
