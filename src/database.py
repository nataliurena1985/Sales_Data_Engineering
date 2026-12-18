import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "1433")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DRIVER = os.getenv("DB_DRIVER", "ODBC+Driver+17+for+SQL+Server")

if not DB_HOST or not DB_NAME:
    raise ValueError("Faltan variables de entorno: DB_HOST o DB_NAME")

# Construye la URL de conexión.
# Si hay usuario/clave usa autenticación SQL; si no, usa Windows Authentication.
if DB_USER and DB_PASSWORD:
    DATABASE_URL = (
        f"mssql+pyodbc://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}/{DB_NAME}?driver={DB_DRIVER}"
    )
else:
    DATABASE_URL = (
        f"mssql+pyodbc://@{DB_HOST}/{DB_NAME}"
        f"?driver={DB_DRIVER}&Trusted_Connection=yes"
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=False)


def get_engine():
    """Retorna el engine de SQLAlchemy para reutilizar en otros módulos."""
    return engine


def test_connection():
    """Prueba la conexión a SQL Server y devuelve True/False."""
    try:
        with engine.connect() as conn:
            db_name = conn.execute(text("SELECT DB_NAME()")).scalar()
            print(f"Conexión exitosa a: {db_name}")
            return True
    except Exception as e:
        print(f"Error de conexión: {e}")
        return False


if __name__ == "__main__":
    test_connection()
