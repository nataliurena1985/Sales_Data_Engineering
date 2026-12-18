import pandas as pd
import streamlit as st

from auth import requerir_autenticacion
from src.supabase_db import obtener_accesos, supabase_configurado

requerir_autenticacion()
st.title("Accesos (Supabase)")

st.write(
    "Esta página muestra registros guardados en Supabase (segunda base de datos, PostgreSQL en la nube). "
    "Cada login/logout se inserta en la tabla `accesos`."
)

if not supabase_configurado():
    st.warning(
        "Supabase no está configurado. Agregá `SUPABASE_URL` y `SUPABASE_KEY` en tu `.env` (local) "
        "o en Secrets (Streamlit Cloud)."
    )
    st.code(
        "SUPABASE_URL=https://<tu-project-ref>.supabase.co\nSUPABASE_KEY=<tu_anon_o_service_role_key>",
        language="toml",
    )
    st.stop()

datos = obtener_accesos(limit=200)
if not datos:
    st.info("No hay registros todavía (o no se pudo leer la tabla `accesos`).")
    st.stop()

df = pd.DataFrame(datos)
st.metric("Registros", f"{len(df):,}")
st.dataframe(df, use_container_width=True)
