"""Autenticación simple para la demo de Streamlit.

Nota: para un entorno productivo se recomienda integrar un proveedor de identidad
(SSO/OAuth) y almacenar credenciales hasheadas en una base segura.
Para esta demo de portfolio se usa una validación básica con usuarios definidos
en `usuarios.py` y soporte opcional por variables de entorno / st.secrets.
"""

from __future__ import annotations

import hmac
import os

import streamlit as st

from usuarios import USUARIOS


def _get_secret(name: str) -> str | None:
    val = os.getenv(name)
    if val not in (None, ""):
        return val
    try:
        from pathlib import Path

        secrets_global = Path.home() / ".streamlit" / "secrets.toml"
        secrets_proyecto = Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml"
        if secrets_global.exists() or secrets_proyecto.exists():
            if name in st.secrets:
                v = st.secrets[name]
                return str(v) if v is not None else None
    except Exception:
        pass
    return None


def _credenciales_validas(usuario: str, password: str) -> bool:
    # Permite sobreescribir credenciales por entorno/secrets (útil en deploy/demo).
    env_user = _get_secret("APP_USER")
    env_pass = _get_secret("APP_PASSWORD")
    if env_user and env_pass:
        return hmac.compare_digest(usuario, env_user) and hmac.compare_digest(password, env_pass)

    esperado = USUARIOS.get(usuario)
    return esperado is not None and hmac.compare_digest(password, esperado)


def _registrar_evento(usuario: str, evento: str) -> None:
    """Registra el evento en Supabase si está configurado (no bloquea el login)."""
    try:
        from src.supabase_db import registrar_acceso

        registrar_acceso(usuario=usuario, evento=evento, detalle="streamlit-app")
    except Exception:
        pass


def login() -> bool:
    """Muestra el formulario de login y retorna True si el usuario está autenticado."""
    if st.session_state.get("autenticado"):
        return True

    st.title("Sales Data - Acceso")
    st.caption("Iniciá sesión para acceder al dashboard.")

    with st.form("login_form", clear_on_submit=False):
        usuario = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        enviado = st.form_submit_button("Ingresar")

    if enviado:
        nombre = usuario.strip()
        if _credenciales_validas(nombre, password):
            st.session_state["autenticado"] = True
            st.session_state["usuario"] = nombre
            _registrar_evento(nombre, "login_exitoso")
            st.rerun()
        else:
            _registrar_evento(nombre or "desconocido", "login_fallido")
            st.error("Usuario o contraseña inválidos.")

    st.info("Demo: usuario `admin` / contraseña `admin123` (cambiar en producción).")
    return False


def logout() -> None:
    """Cierra la sesión actual."""
    usuario = st.session_state.get("usuario") or "desconocido"
    _registrar_evento(usuario, "logout")
    st.session_state["autenticado"] = False
    st.session_state["usuario"] = None


def requerir_autenticacion() -> None:
    """Detiene la página si no hay sesión activa."""
    if not st.session_state.get("autenticado"):
        login()
        st.stop()
