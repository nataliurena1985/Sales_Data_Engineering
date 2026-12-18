import importlib.util
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Cargar variables de entorno desde .env (uso local)
load_dotenv()


def _get_setting(name: str, default: str | None = None) -> str | None:
    """Lee configuración desde entorno o st.secrets (Streamlit Cloud)."""
    value = os.getenv(name)
    if value not in (None, ""):
        return value

    # Lee secrets solo si hay archivos (evita warnings en Streamlit local)
    try:
        from pathlib import Path

        import streamlit as st

        secrets_global = Path.home() / ".streamlit" / "secrets.toml"
        secrets_proyecto = Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml"
        if secrets_global.exists() or secrets_proyecto.exists():
            if name in st.secrets:
                v = st.secrets[name]
                return str(v) if v is not None else default
    except Exception:
        pass
    return default


DB_HOST = _get_setting("DB_HOST")
DB_PORT = _get_setting("DB_PORT", "1433")
DB_NAME = _get_setting("DB_NAME")
DB_USER = _get_setting("DB_USER")
DB_PASSWORD = _get_setting("DB_PASSWORD")
DB_DRIVER = _get_setting("DB_DRIVER", "ODBC+Driver+17+for+SQL+Server")

_engine = None


def db_configurada() -> bool:
    """Indica si hay configuración mínima para conectar a SQL Server."""
    return bool(DB_HOST and DB_NAME)


def get_engine():
    """Retorna el engine de SQLAlchemy (lo crea bajo demanda)."""
    global _engine
    if _engine is not None:
        return _engine
    if not db_configurada():
        raise RuntimeError(
            "Base de datos no configurada. Definí DB_HOST y DB_NAME en .env o en Secrets."
        )
    if importlib.util.find_spec("pyodbc") is None:
        raise RuntimeError(
            "pyodbc no está instalado. Para usar SQL Server instalá pyodbc y el driver ODBC."
        )

    # Si hay usuario/clave usa autenticación SQL; si no, usa Windows Authentication.
    if DB_USER and DB_PASSWORD:
        database_url = (
            f"mssql+pyodbc://{DB_USER}:{DB_PASSWORD}"
            f"@{DB_HOST}/{DB_NAME}?driver={DB_DRIVER}"
        )
    else:
        database_url = (
            f"mssql+pyodbc://@{DB_HOST}/{DB_NAME}"
            f"?driver={DB_DRIVER}&Trusted_Connection=yes"
        )

    _engine = create_engine(database_url, pool_pre_ping=True, echo=False)
    return _engine


def test_connection() -> bool:
    """Prueba la conexión a SQL Server y devuelve True/False."""
    try:
        with get_engine().connect() as conn:
            db_name = conn.execute(text("SELECT DB_NAME()")).scalar()
            print(f"Conexión exitosa a: {db_name}")
            return True
    except Exception as e:
        print(f"Error de conexión: {e}")
        return False


if __name__ == "__main__":
    test_connection()
