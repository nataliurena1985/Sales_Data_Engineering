"""
Panel de Salud del Streaming (Redpanda) — Sales Data Engineering.

Variables requeridas en .env (NUNCA hardcodear valores reales en el código):
    REDPANDA_BROKER=<bootstrap-server:9092>
    REDPANDA_USER=<usuario>
    REDPANDA_PASSWORD=<password>
    REDPANDA_MECHANISM=SCRAM-SHA-256
    REDPANDA_TOPIC=ventas_stream

Dependencias: streamlit>=1.38, pandas, plotly, confluent-kafka, python-dotenv.
Nota: este proyecto usa confluent-kafka (compatible con Redpanda/Kafka). No usa datos mock.
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

# Permite importar `src.*` cuando Streamlit ejecuta la página.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from auth import requerir_autenticacion

# ---------------------------------------------------------------------------
# Configuración base
# ---------------------------------------------------------------------------
load_dotenv()

TOPIC_DEFAULT = "ventas_stream"
MAX_MENSAJES = 20
TIMEOUT_SEG = 8
REFRESH_SEG = 5
LATENCIA_OK_SEG = 10


# ---------------------------------------------------------------------------
# Estilos (Dark Premium Glassmorphism)
# ---------------------------------------------------------------------------
def inyectar_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            --bg: #0a0f1a;
            --card: rgba(17, 24, 39, 0.72);
            --border: rgba(255, 255, 255, 0.08);
            --text: #e5e7eb;
            --muted: #94a3b8;
            --teal: #14b8a6;
            --teal-soft: rgba(20, 184, 166, 0.16);
            --ok: #22c55e;
            --err: #ef4444;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(900px 500px at 90% -10%, rgba(20,184,166,0.12), transparent 60%),
                radial-gradient(700px 400px at 10% 110%, rgba(20,184,166,0.06), transparent 60%),
                #0a0f1a;
            color: var(--text);
        }

        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stSidebar"] {
            background: rgba(10, 15, 26, 0.92);
            border-right: 1px solid var(--border);
        }

        .hero {
            padding: 0.2rem 0 0.6rem 0;
            animation: fadeUp 0.55s ease-out both;
        }
        .hero h1 {
            font-size: 2rem;
            font-weight: 700;
            margin: 0;
            color: #f8fafc;
            letter-spacing: -0.02em;
        }
        .hero p {
            margin: 0.35rem 0 0 0;
            color: var(--muted);
            font-size: 0.98rem;
        }
        .pill {
            display: inline-block;
            margin-left: 0.5rem;
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 600;
            color: var(--teal);
            background: rgba(20,184,166,0.12);
            border: 1px solid rgba(20,184,166,0.25);
            vertical-align: middle;
        }

        .glass {
            background: var(--card);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1rem 1.1rem;
            box-shadow: 0 8px 30px rgba(0,0,0,0.25);
            animation: fadeUp 0.55s ease-out both;
        }
        .kpi-label {
            color: var(--muted);
            font-size: 0.78rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            color: #f8fafc;
            font-size: 1.75rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 0;
        }
        .kpi-delta {
            margin-top: 0.45rem;
            font-size: 0.82rem;
            font-weight: 500;
        }
        .delta-ok { color: var(--ok); }
        .delta-bad { color: var(--err); }
        .delta-muted { color: var(--muted); }

        .status-ok, .status-err {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.45rem 0.85rem;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
        }
        .status-ok {
            color: #86efac;
            background: rgba(34,197,94,0.10);
            border: 1px solid rgba(34,197,94,0.25);
        }
        .status-err {
            color: #fca5a5;
            background: rgba(239,68,68,0.10);
            border: 1px solid rgba(239,68,68,0.25);
        }
        .dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: currentColor;
            box-shadow: 0 0 0 4px rgba(255,255,255,0.03);
        }

        .section-title {
            font-size: 1rem;
            font-weight: 600;
            color: #f1f5f9;
            margin: 0.2rem 0 0.8rem 0;
        }

        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(16px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Ajustes suaves a widgets nativos */
        div[data-testid="stMetric"] {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 0.9rem 1rem;
        }
        .stButton > button {
            background: rgba(20,184,166,0.14);
            color: #99f6e4;
            border: 1px solid rgba(20,184,166,0.35);
            border-radius: 10px;
            font-weight: 600;
        }
        .stButton > button:hover {
            border-color: rgba(20,184,166,0.7);
            color: #ccfbf1;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Utilidades de configuración / conexión
# ---------------------------------------------------------------------------
def _get_env(nombre: str, default: str | None = None) -> str | None:
    """Lee config desde entorno (cargado por dotenv) o st.secrets si existe."""
    valor = os.getenv(nombre)
    if valor not in (None, ""):
        return valor
    try:
        if nombre in st.secrets:
            v = st.secrets[nombre]
            return str(v) if v is not None else default
    except Exception:
        pass
    return default


def config_redpanda() -> dict[str, str]:
    requeridas = ["REDPANDA_BROKER", "REDPANDA_USER", "REDPANDA_PASSWORD"]
    faltantes = [k for k in requeridas if not _get_env(k)]
    if faltantes:
        raise ValueError(
            "Faltan variables de entorno: " + ", ".join(faltantes)
        )
    return {
        "bootstrap.servers": _get_env("REDPANDA_BROKER", ""),
        "security.protocol": "SASL_SSL",
        "sasl.mechanism": _get_env("REDPANDA_MECHANISM", "SCRAM-SHA-256") or "SCRAM-SHA-256",
        "sasl.username": _get_env("REDPANDA_USER", ""),
        "sasl.password": _get_env("REDPANDA_PASSWORD", ""),
    }


def nombre_topic() -> str:
    return _get_env("REDPANDA_TOPIC", TOPIC_DEFAULT) or TOPIC_DEFAULT


@st.cache_resource(show_spinner=False)
def obtener_consumer() -> Any:
    """Crea un KafkaConsumer (confluent-kafka) cacheado por proceso."""
    from confluent_kafka import Consumer

    cfg = config_redpanda()
    cfg.update(
        {
            "group.id": f"sales-health-ui-{uuid.uuid4()}",
            "auto.offset.reset": "latest",
            "enable.auto.commit": False,
            "session.timeout.ms": 10000,
            "socket.timeout.ms": 10000,
        }
    )
    return Consumer(cfg)


# ---------------------------------------------------------------------------
# Lectura y normalización de mensajes
# ---------------------------------------------------------------------------
def _decodificar(raw: bytes | None) -> Any:
    if raw is None:
        return None
    texto = raw.decode("utf-8", errors="replace")
    try:
        return json.loads(texto)
    except Exception:
        return {"raw": texto}


def _parse_ts(valor: Any) -> datetime | None:
    if valor in (None, ""):
        return None
    if isinstance(valor, datetime):
        dt = valor
    else:
        s = str(valor).strip().replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(s)
        except ValueError:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(s[:19], fmt)
                    break
                except ValueError:
                    continue
            else:
                return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _pick(evento: dict[str, Any], *claves: str, default: Any = None) -> Any:
    for c in claves:
        if c in evento and evento[c] not in (None, ""):
            return evento[c]
    return default


def normalizar_evento(evento: Any, particion: int, offset: int) -> dict[str, Any] | None:
    if not isinstance(evento, dict):
        return None
    ts = _parse_ts(_pick(evento, "timestamp", "DateKey", "fecha"))
    if ts is None:
        return None

    precio = _pick(evento, "precio", "UnitPrice", "monto", default=0)
    cantidad = _pick(evento, "cantidad", "SalesQuantity", default=1)
    try:
        precio_f = float(precio)
    except (TypeError, ValueError):
        precio_f = 0.0
    try:
        cantidad_i = int(float(cantidad))
    except (TypeError, ValueError):
        cantidad_i = 0
    monto = _pick(evento, "monto", default=None)
    try:
        monto_f = float(monto) if monto is not None else precio_f * cantidad_i
    except (TypeError, ValueError):
        monto_f = precio_f * cantidad_i

    return {
        "id": str(_pick(evento, "id", "OrderID", "order_id", default=f"{particion}-{offset}")),
        "producto": str(_pick(evento, "producto", "ProductDescription", "ProductKey", default="N/D")),
        "categoria": str(_pick(evento, "categoria", "Category", "ProductSubcategoryName", default="N/D")),
        "tienda": str(_pick(evento, "tienda", "StoreName", "StoreKey", default="N/D")),
        "cantidad": cantidad_i,
        "precio": precio_f,
        "monto": round(monto_f, 2),
        "metodo_pago": str(_pick(evento, "metodo_pago", "canal", "ChannelName", "channelKey", default="N/D")),
        "timestamp": ts,
        "particion": particion,
        "offset": offset,
    }


def leer_ultimos_mensajes(max_mensajes: int = MAX_MENSAJES) -> list[dict[str, Any]]:
    """Lee los últimos N mensajes reales del topic (sin commits)."""
    from confluent_kafka import TopicPartition

    consumer = obtener_consumer()
    topic = nombre_topic()

    md = consumer.list_topics(topic, timeout=TIMEOUT_SEG)
    meta = md.topics.get(topic)
    if meta is None or meta.error is not None or not meta.partitions:
        raise RuntimeError(
            f"No se pudo acceder al topic '{topic}'. Verificá que exista y que el usuario tenga permisos."
        )

    asignaciones: list[TopicPartition] = []
    for p in sorted(meta.partitions):
        low, high = consumer.get_watermark_offsets(TopicPartition(topic, p), timeout=TIMEOUT_SEG)
        if high <= low:
            continue
        inicio = max(low, high - max_mensajes)
        asignaciones.append(TopicPartition(topic, p, inicio))

    if not asignaciones:
        return []

    consumer.assign(asignaciones)

    eventos: list[dict[str, Any]] = []
    deadline = time.time() + TIMEOUT_SEG
    vacios = 0
    while len(eventos) < max_mensajes and time.time() < deadline:
        msg = consumer.poll(0.5)
        if msg is None:
            vacios += 1
            # Si ya leímos algo y no llegan más, cortamos.
            if eventos and vacios >= 4:
                break
            continue
        if msg.error():
            # EOF de partición: ignorar.
            code = msg.error().code()
            if code == -191:  # _PARTITION_EOF
                continue
            # Otros errores transitorios se informan.
            raise RuntimeError(f"Error al leer Kafka/Redpanda: {msg.error()}")

        evento = _decodificar(msg.value())
        normalizado = normalizar_evento(evento, msg.partition(), msg.offset())
        if normalizado is not None:
            eventos.append(normalizado)

    # Ordenar por timestamp desc y quedarse con los últimos N
    eventos.sort(key=lambda x: x["timestamp"], reverse=True)
    return eventos[:max_mensajes]


# ---------------------------------------------------------------------------
# Cálculos (reales, sobre mensajes recibidos)
# ---------------------------------------------------------------------------
def calcular_metricas(eventos: list[dict[str, Any]]) -> dict[str, Any]:
    ahora = datetime.now(timezone.utc)
    if not eventos:
        return {
            "ultima": None,
            "latencia_s": None,
            "throughput": 0.0,
            "ventana_min": 0.0,
            "estado_latencia": "sin_datos",
        }

    ultima = eventos[0]
    latencia_s = max(0.0, (ahora - ultima["timestamp"]).total_seconds())

    tiempos = [e["timestamp"] for e in eventos]
    t_min = min(tiempos)
    t_max = max(tiempos)
    ventana_min = max((t_max - t_min).total_seconds() / 60.0, 1 / 60)  # mínimo 1s
    throughput = len(eventos) / ventana_min

    return {
        "ultima": ultima,
        "latencia_s": latencia_s,
        "throughput": throughput,
        "ventana_min": ventana_min,
        "estado_latencia": "ok" if latencia_s < LATENCIA_OK_SEG else "alta",
    }


def preparar_df(eventos: list[dict[str, Any]]) -> pd.DataFrame:
    if not eventos:
        return pd.DataFrame()
    df = pd.DataFrame(eventos).copy()
    df["hora"] = df["timestamp"].dt.strftime("%H:%M:%S")
    df["latencia_s"] = (datetime.now(timezone.utc) - df["timestamp"]).dt.total_seconds().clip(lower=0)
    return df


# ---------------------------------------------------------------------------
# Renderizado
# ---------------------------------------------------------------------------
def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>📡 Salud del Streaming <span class="pill">EN VIVO</span></h1>
            <p>Monitor en tiempo real del topic <code>ventas_stream</code> · Redpanda Cloud</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_error(e: Exception) -> None:
    msg = str(e)
    # No exponer secretos ni tracebacks
    for secreto in ("sasl.password", "password", "PASSWORD"):
        if secreto.lower() in msg.lower():
            msg = "Error de conexión/autenticación con Redpanda."
            break
    st.markdown(
        """
        <div class="glass" style="border-color: rgba(239,68,68,0.25); margin: 0.5rem 0 1rem 0;">
            <div class="status-err"><span class="dot"></span>Sin conexión al streaming</div>
            <p style="color:#cbd5e1; margin:0.8rem 0 0.2rem 0; font-size:0.92rem;">
                No se pudieron leer métricas reales en este momento. Causas más comunes:
            </p>
            <ul style="color:#94a3b8; margin:0.2rem 0 0 1.1rem; font-size:0.88rem;">
                <li><b>Producer apagado</b>: no están llegando eventos nuevos al topic.</li>
                <li><b>Incidente o credenciales</b>: problema de red/SSL/SASL o broker de Redpanda Cloud no disponible.</li>
                <li><b>Permisos</b>: el usuario no tiene acceso de lectura al topic.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"Detalle técnico (seguro): {msg}")
    if st.button("🔄 Reintentar conexión", use_container_width=False):
        st.cache_resource.clear()
        st.rerun()


def render_kpis(metricas: dict[str, Any]) -> None:
    ultima = metricas["ultima"]
    lat = metricas["latencia_s"]
    thr = metricas["throughput"]

    c1, c2, c3 = st.columns(3)

    with c1:
        producto = ultima["producto"] if ultima else "Sin datos"
        precio = f"${ultima['precio']:,.2f}" if ultima else "—"
        tienda = ultima["tienda"] if ultima else "—"
        st.markdown(
            f"""
            <div class="glass">
                <div class="kpi-label">🛒 Última venta</div>
                <div class="kpi-value" style="font-size:1.45rem;">{producto}</div>
                <div class="kpi-delta delta-muted">Precio: <span style="color:#5eead4;font-weight:600;">{precio}</span> · {tienda}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        lat_txt = f"{lat:.1f} s" if lat is not None else "—"
        if metricas["estado_latencia"] == "ok":
            delta = '<span class="delta-ok">🟢 OK (&lt; 10s)</span>'
        elif metricas["estado_latencia"] == "alta":
            delta = '<span class="delta-bad">🔴 Alta (&gt;= 10s)</span>'
        else:
            delta = '<span class="delta-muted">Sin datos</span>'
        st.markdown(
            f"""
            <div class="glass">
                <div class="kpi-label">⏱️ Latencia en vivo</div>
                <div class="kpi-value">{lat_txt}</div>
                <div class="kpi-delta">{delta}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        thr_txt = f"{thr:,.1f}" if ultima else "0.0"
        ventana = metricas.get("ventana_min", 0)
        st.markdown(
            f"""
            <div class="glass">
                <div class="kpi-label">📊 Throughput</div>
                <div class="kpi-value">{thr_txt}</div>
                <div class="kpi-delta delta-muted">ventas/minuto · ventana {ventana:.1f} min</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_grafico(df: pd.DataFrame) -> None:
    st.markdown('<div class="section-title">Latencia end-to-end (últimos mensajes)</div>', unsafe_allow_html=True)
    if df.empty:
        st.info("No hay mensajes para graficar.")
        return

    g = df.sort_values("timestamp").copy()
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=g["timestamp"],
            y=g["latencia_s"],
            mode="lines+markers",
            name="Latencia (s)",
            line=dict(color="#14b8a6", width=3, shape="spline"),
            marker=dict(size=7, color="#2dd4bf", line=dict(color="#0f766e", width=1)),
            fill="tozeroy",
            fillcolor="rgba(20,184,166,0.10)",
            hovertemplate="<b>%{x|%H:%M:%S}</b><br>Latencia: %{y:.2f} s<extra></extra>",
        )
    )
    fig.add_hline(
        y=LATENCIA_OK_SEG,
        line_dash="dot",
        line_color="rgba(239,68,68,0.55)",
        annotation_text="umbral 10s",
        annotation_font_color="#fca5a5",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,24,39,0.35)",
        font=dict(color="#cbd5e1", family="Inter"),
        margin=dict(l=20, r=20, t=20, b=20),
        height=360,
        xaxis=dict(
            title="Hora (HH:MM:SS)",
            gridcolor="rgba(148,163,184,0.10)",
            tickformat="%H:%M:%S",
        ),
        yaxis=dict(
            title="Segundos",
            gridcolor="rgba(148,163,184,0.10)",
            zerolinecolor="rgba(148,163,184,0.10)",
        ),
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_tabla(df: pd.DataFrame) -> None:
    st.markdown('<div class="section-title">Últimas 5 ventas</div>', unsafe_allow_html=True)
    if df.empty:
        st.info("Sin ventas para mostrar.")
        return

    tabla = df.sort_values("timestamp", ascending=False).head(5)[
        ["producto", "tienda", "cantidad", "monto", "hora"]
    ].rename(
        columns={
            "producto": "Producto",
            "tienda": "Tienda",
            "cantidad": "Cantidad",
            "monto": "Monto ($)",
            "hora": "Hora",
        }
    )
    st.dataframe(tabla, use_container_width=True, hide_index=True)


def render_tecnico(df: pd.DataFrame) -> None:
    broker = _get_env("REDPANDA_BROKER", "(no configurado)")
    topic = nombre_topic()
    mecanismo = _get_env("REDPANDA_MECHANISM", "SCRAM-SHA-256")
    ultimo_ts = df["timestamp"].max().isoformat() if not df.empty else "sin mensajes"
    ahora = datetime.now(timezone.utc).isoformat()

    with st.expander("🔧 Información técnica"):
        st.code(
            f"broker     = {broker}\n"
            f"topic      = {topic}\n"
            f"mecanismo  = {mecanismo}\n"
            f"seguridad  = SASL_SSL\n"
            f"mensajes   = {len(df)} (últimos leídos)\n"
            f"ultimo_ts  = {ultimo_ts}\n"
            f"consulta   = {ahora}\n"
            f"refresh    = cada {REFRESH_SEG}s (@st.fragment)",
            language="text",
        )
        st.caption(
            "Las credenciales se leen desde .env / st.secrets y nunca se muestran en pantalla."
        )


# ---------------------------------------------------------------------------
# App principal
# ---------------------------------------------------------------------------
def main() -> None:
    requerir_autenticacion()
    inyectar_css()
    render_header()

    @st.fragment(run_every=REFRESH_SEG)
    def panel_vivo() -> None:
        try:
            eventos = leer_ultimos_mensajes(MAX_MENSAJES)
        except Exception as e:
            # No romper la app ni mostrar traceback
            st.markdown(
                '<div style="margin:0.4rem 0 0.8rem 0;"><span class="status-err"><span class="dot"></span>Desconectado</span></div>',
                unsafe_allow_html=True,
            )
            render_error(e)
            render_tecnico(pd.DataFrame())
            return

        df = preparar_df(eventos)
        metricas = calcular_metricas(eventos)

        estado = "ok" if eventos else "warn"
        if estado == "ok":
            st.markdown(
                '<div style="margin:0.4rem 0 1rem 0;"><span class="status-ok"><span class="dot"></span>Conectado a Redpanda · datos reales</span></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div style="margin:0.4rem 0 1rem 0;"><span class="status-err"><span class="dot"></span>Conectado pero sin mensajes</span></div>',
                unsafe_allow_html=True,
            )
            st.warning(
                "No hay mensajes en el topic en este momento. "
                "Causas comunes: el producer está apagado o todavía no se publicaron eventos. "
                "Podés publicar uno desde la página 'Ventas en Tiempo Real' o con "
                "`python etl/stream_consumer.py --publicar 1`."
            )

        render_kpis(metricas)
        st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

        st.markdown('<div class="glass" style="padding:1rem 1rem 0.2rem 1rem;">', unsafe_allow_html=True)
        render_grafico(df)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        render_tabla(df)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
        render_tecnico(df)

    panel_vivo()


main()
