import pandas as pd
import streamlit as st
from sqlalchemy import text

from auth import requerir_autenticacion
from src.database import get_engine

requerir_autenticacion()
st.title("Ventas")

engine = get_engine()

@st.cache_data(ttl=300)
def cargar_ventas():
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
    df = cargar_ventas()
    total = df["SalesAmount"].sum() if "SalesAmount" in df.columns else 0
    operaciones = len(df)
    ticket = df["SalesAmount"].mean() if "SalesAmount" in df.columns and operaciones else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total ventas (muestra)", f"{total:,.2f}")
    c2.metric("Operaciones (muestra)", f"{operaciones:,}")
    c3.metric("Ticket promedio", f"{ticket:,.2f}")

    st.subheader("Muestra de FactSales")
    st.dataframe(df, use_container_width=True)
except Exception as e:
    st.error("No se pudieron cargar las ventas. Revisá la conexión a SQL Server.")
    st.caption(f"Detalle: {e}")
