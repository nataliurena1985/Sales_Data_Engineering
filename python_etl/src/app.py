
import streamlit as st
import pandas as pd

# Configuración
st.set_page_config(
    page_title="Sales Data Engineering",
    page_icon="📊",
    layout="wide"
)

# Título
st.title("📊 Sales Data Engineering")
st.subheader("Análisis y procesamiento de datos de ventas")

# Archivos disponibles
archivos = {
    "Calendario": "DimCalendar.csv",
    "Canales": "DimChannel.csv",
    "Productos": "DimProduct.csv",
    "Tiendas": "DimStores.csv",
    "Ventas": "FactSales.csv"
}

# Menú lateral
st.sidebar.title("Menú")
opcion = st.sidebar.selectbox(
    "Seleccionar tabla",
    list(archivos.keys())
)

# Cargar datos
@st.cache_data
def cargar_datos(nombre):
    ruta = f"data/raw/{nombre}"
    return pd.read_csv(ruta)

df = cargar_datos(archivos[opcion])

# Indicadores
col1, col2, col3 = st.columns(3)

col1.metric("Registros", f"{len(df):,}")
col2.metric("Columnas", len(df.columns))
col3.metric("Duplicados", int(df.duplicated().sum()))

# Visualización
st.header(f"Tabla: {opcion}")

st.dataframe(df, use_container_width=True)

# Información
st.subheader("Información de calidad de datos")

calidad = pd.DataFrame({
    "Columna": df.columns,
    "Tipo de dato": df.dtypes.astype(str).values,
    "Valores nulos": df.isnull().sum().values
})

st.dataframe(calidad, use_container_width=True)
