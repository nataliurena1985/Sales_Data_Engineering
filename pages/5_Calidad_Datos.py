import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from etl.validation import validar_ventas
from src.database import get_engine

requerir_autenticacion()
st.title("Calidad de Datos")

st.write(
    "Esta página muestra controles básicos de calidad sobre la tabla de hechos. "
    "En un pipeline completo estos checks se ejecutan antes de cargar la capa Gold."
)

engine = get_engine()

@st.cache_data(ttl=300)
def cargar_muestra_ventas():
    return pd.read_sql("SELECT TOP 5000 * FROM dbo.FactSales", engine)

try:
    df = cargar_muestra_ventas()
    reporte = validar_ventas(df)

    c1, c2, c3 = st.columns(3)
    c1.metric("Filas analizadas", f"{reporte['filas']:,}")
    c2.metric("Duplicados", f"{reporte['duplicados']:,}")
    c3.metric("Columnas faltantes", f"{len(reporte['faltan_columnas'])}")

    st.subheader("Nulos por columna")
    nulos = pd.Series(reporte["nulos_por_columna"]).sort_values(ascending=False)
    st.dataframe(nulos.rename("nulos").to_frame(), use_container_width=True)

    if reporte["faltan_columnas"]:
        st.warning(f"Faltan columnas requeridas: {', '.join(reporte['faltan_columnas'])}")
    else:
        st.success("Estructura mínima esperada: OK.")
except Exception as e:
    st.error("No se pudo ejecutar el control de calidad.")
    st.caption(f"Detalle: {e}")
