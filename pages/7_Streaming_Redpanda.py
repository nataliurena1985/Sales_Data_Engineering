from datetime import datetime, timezone

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sales Data", layout="wide")

from auth import requerir_autenticacion
from src.redpanda import (
    evento_ejemplo,
    leer_mensajes,
    publicar_evento,
    redpanda_configurado,
)
from src.supabase_db import (
    obtener_ventas_tiempo_real,
    registrar_venta_tiempo_real,
)

requerir_autenticacion()
st.title("📊 Sales Data — Ventas en Tiempo Real")

st.write(
    "Flujo: **Redpanda** (eventos) → **consumer Python** → **Supabase** "
    "(`ventas_tiempo_real`) → **dashboard Streamlit** con actualización automática."
)

# ---------------------------------------------------------------------
# Controles del productor / consumidor
# ---------------------------------------------------------------------
st.subheader("⚙️ Generar y consumir eventos")
c1, c2, c3 = st.columns(3)

with c1:
    if st.button("⚡ Generar 5 ventas de prueba", use_container_width=True):
        guardadas = sum(
            1 for _ in range(5) if registrar_venta_tiempo_real(evento_ejemplo())
        )
        if guardadas:
            st.success(f"{guardadas} ventas guardadas en Supabase.")
            st.rerun()
        else:
            st.error("No se pudo escribir en Supabase. Revisá la tabla y las policies.")

with c2:
    if st.button("📤 Publicar en Redpanda", use_container_width=True):
        if not redpanda_configurado():
            st.warning("Faltan variables de Redpanda en el entorno.")
        else:
            try:
                publicar_evento(evento_ejemplo(), clave="venta-demo")
                st.success("Evento publicado en el topic.")
            except Exception as e:
                st.error("No se pudo publicar.")
                st.caption(str(e))

with c3:
    if st.button("💾 Consumir y guardar", use_container_width=True):
        if not redpanda_configurado():
            st.warning("Faltan variables de Redpanda en el entorno.")
        else:
            try:
                mensajes = leer_mensajes(max_mensajes=10, timeout_seg=12)
                guardados = sum(
                    1
                    for m in mensajes
                    if isinstance(m["evento"], dict)
                    and registrar_venta_tiempo_real(m["evento"])
                )
                if mensajes:
                    st.success(f"Leídos {len(mensajes)} · guardados {guardados}.")
                else:
                    st.info("El topic no tiene mensajes nuevos.")
            except Exception as e:
                st.error("No se pudo leer Redpanda.")
                st.caption(str(e))
                if "resolve" in str(e).lower():
                    st.warning(
                        "El host del broker no resuelve. Copiá el **bootstrap server** "
                        "exacto desde Redpanda Cloud → Cluster → Connection."
                    )

st.markdown("---")


# ---------------------------------------------------------------------
# Dashboard con autorefresh: solo se recarga este bloque cada 3 segundos
# ---------------------------------------------------------------------
def panel_tiempo_real():
    datos = obtener_ventas_tiempo_real(limit=500)

    if not datos:
        st.info(
            "Todavía no hay datos en `ventas_tiempo_real`. "
            "Hacé clic en **Generar 5 ventas de prueba** o ejecutá "
            "`python etl/stream_consumer.py --simular 5`."
        )
        return

    df = pd.DataFrame(datos)
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce").fillna(0)
    df["cantidad"] = pd.to_numeric(df["cantidad"], errors="coerce").fillna(0)
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    df = df.dropna(subset=["timestamp"])

    hoy = datetime.now(timezone.utc).date()
    total_hoy = df.loc[df["timestamp"].dt.date == hoy, "monto"].sum()
    ticket = df["monto"].mean() if len(df) else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("💰 Total hoy", f"${total_hoy:,.2f}")
    k2.metric("🧾 Operaciones", f"{len(df):,}")
    k3.metric("🎟️ Ticket promedio", f"${ticket:,.2f}")
    k4.metric("🕐 Actualizado", datetime.now(timezone.utc).strftime("%H:%M:%S"))

    st.caption(f"Mostrando las últimas {len(df)} ventas · refresh automático cada 3 s")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Ventas por tienda")
        por_tienda = (
            df.groupby("tienda")["monto"].sum().sort_values(ascending=False).head(10)
        )
        if len(por_tienda):
            st.bar_chart(por_tienda)
        else:
            st.caption("Sin datos para graficar.")

    with col2:
        st.subheader("🕐 Últimas ventas")
        ultimas = df.sort_values("timestamp", ascending=False).head(10)
        st.dataframe(
            ultimas[["producto", "tienda", "cantidad", "monto"]].rename(
                columns={
                    "producto": "Producto",
                    "tienda": "Tienda",
                    "cantidad": "Cant.",
                    "monto": "Monto",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Ver datos crudos"):
        st.dataframe(df, use_container_width=True, hide_index=True)


if hasattr(st, "fragment"):
    # Streamlit >= 1.38: se actualiza solo este bloque cada 3 segundos.
    panel_autorefresh = st.fragment(run_every="3s")(panel_tiempo_real)
else:
    # Compatibilidad con versiones antiguas: botón manual de actualización.
    st.caption(
        "Auto-refresh disponible con Streamlit >= 1.38. "
        "Actualizá con el botón o ejecutá `pip install -U streamlit`."
    )
    if st.button("🔄 Actualizar datos"):
        st.rerun()
    panel_autorefresh = panel_tiempo_real

panel_autorefresh()
