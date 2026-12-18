import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from src.database import db_configurada, get_engine
from src.demo_data import cargar_demo, demo_disponible, modo_demo_habilitado

requerir_autenticacion()
st.title("Ventas")


@st.cache_data(ttl=300)
def cargar_ventas_db():
    engine = get_engine()
    query = """
    SELECT TOP 1000
        SalesKey, DateKey, channelKey, StoreKey, ProductKey,
        UnitCost, UnitPrice, SalesQuantity, ReturnQuantity,
        ReturnAmount, DiscountQuantity, DiscountAmount,
        TotalCost, SalesAmount
    FROM dbo.FactSales
    """
    return pd.read_sql(query, engine)


try:
    if db_configurada():
        df = cargar_ventas_db()
        fuente = "SQL Server"
    else:
        raise RuntimeError("Sin configuración de DB")
except Exception:
    if modo_demo_habilitado() and demo_disponible():
        df = cargar_demo("FactSales_demo.csv")
        fuente = "modo demo (CSV)"
        st.info("Mostrando datos de demo (sin conexión a SQL Server).", icon="ℹ️")
    else:
        st.error("No se pudieron cargar las ventas. Revisá la conexión a SQL Server.")
        st.stop()

total = df["SalesAmount"].sum() if "SalesAmount" in df.columns else 0
operaciones = len(df)
ticket = df["SalesAmount"].mean() if "SalesAmount" in df.columns and operaciones else 0

c1, c2, c3 = st.columns(3)
c1.metric("Total ventas (muestra)", f"{total:,.2f}")
c2.metric("Operaciones (muestra)", f"{operaciones:,}")
c3.metric("Ticket promedio", f"{ticket:,.2f}")

st.caption(f"Fuente: {fuente}")
st.subheader("Muestra de FactSales")
st.dataframe(df, use_container_width=True)
