import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from etl.validation import validar_ventas
from src.database import db_configurada, get_engine
from src.demo_data import cargar_demo, demo_disponible, modo_demo_habilitado

requerir_autenticacion()
st.title("Calidad de Datos")

st.write(
    "Esta página muestra controles básicos de calidad sobre la tabla de hechos. "
    "En un pipeline completo estos checks se ejecutan antes de cargar la capa Gold."
)


@st.cache_data(ttl=300)
def cargar_muestra_ventas_db():
    return pd.read_sql("SELECT TOP 5000 * FROM dbo.FactSales", get_engine())


try:
    if db_configurada():
        df = cargar_muestra_ventas_db()
        fuente = "SQL Server"
    else:
        raise RuntimeError("Sin configuración de DB")
except Exception as e:
    if modo_demo_habilitado() and demo_disponible():
        df = cargar_demo("FactSales_demo.csv")
        fuente = "modo demo (CSV)"
        st.info("Mostrando datos de demo (sin conexión a SQL Server).", icon="ℹ️")
    else:
        st.error("No se pudo ejecutar el control de calidad.")
        st.caption(f"Detalle: {e}")
        st.stop()

reporte = validar_ventas(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Filas analizadas", f"{reporte['filas']:,}")
c2.metric("Duplicados", f"{reporte['duplicados']:,}")
c3.metric("Columnas faltantes", f"{len(reporte['faltan_columnas'])}")
c4.metric("Esquema", reporte.get("esquema_detectado", "-"))

st.caption(f"Fuente: {fuente}")
st.write(f"**Columnas detectadas:** {', '.join(reporte['columnas_analizadas'])}")

st.subheader("Nulos por columna")
nulos = pd.Series(reporte["nulos_por_columna"]).sort_values(ascending=False)
st.dataframe(nulos.rename("nulos").to_frame(), use_container_width=True)

if reporte["faltan_columnas"]:
    st.warning(f"Faltan columnas requeridas: {', '.join(reporte['faltan_columnas'])}")
else:
    st.success("Estructura mínima esperada: OK.")
