"""Integración con Supabase (segunda base de datos - PostgreSQL en la nube).

Se usa para registrar accesos/actividad de la app (auditoría simple).
La app funciona aunque Supabase no esté configurado.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

_client = None


def _read_secrets_toml() -> dict:
    candidates = [
        Path.home() / ".streamlit" / "secrets.toml",
        Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml",
    ]
    for p in candidates:
        if p.exists():
            try:
                try:
                    import tomllib  # py>=3.11
                except Exception:
                    import toml as tomllib  # type: ignore
                return tomllib.loads(p.read_text(encoding="utf-8"))
            except Exception:
                return {}
    return {}


def _get_setting(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value not in (None, ""):
        return value

    # 1) st.secrets (cuando corre en Streamlit)
    try:
        import streamlit as st

        secrets_global = Path.home() / ".streamlit" / "secrets.toml"
        secrets_proyecto = Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml"
        if secrets_global.exists() or secrets_proyecto.exists():
            if name in st.secrets:
                v = st.secrets[name]
                return str(v) if v is not None else default
    except Exception:
        pass

    # 2) Fallback: leer secrets.toml directo (útil fuera de `streamlit run`)
    data = _read_secrets_toml()
    if name in data:
        v = data[name]
        return str(v) if v is not None else default
    return default


def supabase_configurado() -> bool:
    return bool(_get_setting("SUPABASE_URL") and _get_setting("SUPABASE_KEY"))


def get_supabase_client():
    """Crea (una vez) y retorna el cliente de Supabase."""
    global _client
    if _client is not None:
        return _client
    if not supabase_configurado():
        raise RuntimeError("Supabase no configurado (faltan SUPABASE_URL/SUPABASE_KEY).")

    try:
        from supabase import create_client
    except Exception as e:
        raise RuntimeError(
            "Falta el paquete 'supabase'. Instalalo con: pip install supabase"
        ) from e

    url = _get_setting("SUPABASE_URL")
    key = _get_setting("SUPABASE_KEY")
    _client = create_client(url, key)
    return _client


def registrar_acceso(usuario: str, evento: str = "login", detalle: str | None = None) -> bool:
    """Inserta un registro de acceso en la tabla `accesos`.

    Retorna True si se guardó, False si Supabase no está configurado o falla.
    """
    if not supabase_configurado():
        return False
    try:
        client = get_supabase_client()
        payload: dict[str, Any] = {
            "usuario": usuario,
            "evento": evento,
            "detalle": detalle,
            "fecha": datetime.now(timezone.utc).isoformat(),
        }
        client.table("accesos").insert(payload).execute()
        return True
    except Exception:
        # No rompemos la app si falla el registro de auditoría.
        return False


def obtener_accesos(limit: int = 100) -> list[dict[str, Any]]:
    """Devuelve los últimos accesos registrados (o lista vacía)."""
    if not supabase_configurado():
        return []
    try:
        client = get_supabase_client()
        resp = (
            client.table("accesos")
            .select("id,usuario,evento,detalle,fecha")
            .order("fecha", desc=True)
            .limit(limit)
            .execute()
        )
        return resp.data or []
    except Exception:
        return []


# ---------------------------------------------------------------------
# Ventas en tiempo real (Redpanda -> Supabase -> Streamlit)
# ---------------------------------------------------------------------

def _primer_valor(evento: dict[str, Any], *claves: str, default: Any = None) -> Any:
    for clave in claves:
        if clave in evento and evento[clave] not in (None, ""):
            return evento[clave]
    return default


def normalizar_venta(evento: dict[str, Any]) -> dict[str, Any]:
    """Adapta cualquier evento de Redpanda al esquema de `ventas_tiempo_real`.

    Acepta tanto el esquema de negocio (producto/tienda/precio/cantidad)
    como las columnas del FactSales real (ProductKey/StoreKey/SalesQuantity).
    """
    precio = _primer_valor(evento, "precio", "UnitPrice", default=0) or 0
    cantidad = _primer_valor(
        evento, "cantidad", "SalesQuantity", default=0
    ) or 0
    monto = _primer_valor(evento, "monto", "SalesAmount", default=None)

    try:
        precio = float(precio)
    except (TypeError, ValueError):
        precio = 0.0
    try:
        cantidad = int(float(cantidad))
    except (TypeError, ValueError):
        cantidad = 0
    if monto is None:
        monto = precio * cantidad
    try:
        monto = float(monto)
    except (TypeError, ValueError):
        monto = 0.0

    order_id = _primer_valor(evento, "order_id", "OrderID", default=0)
    try:
        order_id = int(float(order_id))
    except (TypeError, ValueError):
        # OrderID de demo como string -> número estable y único
        order_id = int(datetime.now(timezone.utc).timestamp() * 1000) % 2_000_000_000

    return {
        "order_id": order_id,
        "producto": str(
            _primer_valor(
                evento, "producto", "ProductDescription", "ProductKey", default="N/D"
            )
        ),
        "tienda": str(
            _primer_valor(evento, "tienda", "StoreName", "StoreKey", default="N/D")
        ),
        "cantidad": cantidad,
        "precio": round(precio, 2),
        "monto": round(monto, 2),
        "timestamp": str(
            _primer_valor(
                evento,
                "timestamp",
                "fecha",
                "DateKey",
                default=datetime.now(timezone.utc).isoformat(),
            )
        ),
    }


def registrar_venta_tiempo_real(evento: dict[str, Any]) -> bool:
    """Inserta una venta streaming en `public.ventas_tiempo_real`."""
    if not supabase_configurado():
        return False
    try:
        client = get_supabase_client()
        client.table("ventas_tiempo_real").insert(normalizar_venta(evento)).execute()
        return True
    except Exception:
        return False


def obtener_ventas_tiempo_real(limit: int = 500) -> list[dict[str, Any]]:
    """Devuelve las últimas ventas streaming (o lista vacía)."""
    if not supabase_configurado():
        return []
    try:
        client = get_supabase_client()
        resp = (
            client.table("ventas_tiempo_real")
            .select("id,order_id,producto,tienda,cantidad,precio,monto,timestamp")
            .order("timestamp", desc=True)
            .limit(limit)
            .execute()
        )
        return resp.data or []
    except Exception:
        return []
