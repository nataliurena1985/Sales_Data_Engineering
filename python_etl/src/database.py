import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# ==========================================
# Cargar variables de entorno desde .env
# ==========================================
load_dotenv()

# ==========================================
# Leer variables
# ==========================================
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "1433")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DRIVER = os.getenv("DB_DRIVER", "ODBC+Driver+17+for+SQL+Server")

# ==========================================
# Validar variables obligatorias
# ==========================================
if not DB_HOST or not DB_NAME:
    raise ValueError("Faltan variables de entorno: DB_HOST o DB_NAME")

# ==========================================
# Construir URL de conexión
# ==========================================
# Como tu SQL Server usa "Shared memory" (sin puerto TCP),
# NO incluimos el puerto en la URL.
if DB_USER and DB_PASSWORD:
    # Autenticación SQL Server (usuario y contraseña)
    DATABASE_URL = (
        f"mssql+pyodbc://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}/{DB_NAME}"
        f"?driver={DB_DRIVER}"
    )
else:
    # Windows Authentication (tu caso) ✅
    DATABASE_URL = (
        f"mssql+pyodbc://@{DB_HOST}/{DB_NAME}"
        f"?driver={DB_DRIVER}&Trusted_Connection=yes"
    )

# ==========================================
# Crear el engine de SQLAlchemy
# ==========================================
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False
)

# ==========================================
# Función para probar la conexión
# ==========================================
def test_connection():
    """Prueba la conexión a la base de datos"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT DB_NAME() AS BaseDeDatos"))
            db_name = result.fetchone()[0]
            print(f"✅ ¡Conexión exitosa a: {db_name}!")
            return True
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False

# ==========================================
# Función para obtener el engine
# ==========================================
def get_engine():
    """Retorna el engine de SQLAlchemy (para otros módulos)"""
    return engine

# ==========================================
# Ejecutar prueba si se corre directamente
# ==========================================
if __name__ == "__main__":
    print("🔌 Probando conexión a SQL Server...")
    print(f"📊 Base de datos: {DB_NAME}")
    print(f"🖥️  Servidor: {DB_HOST}")
    print(f"🔑 Autenticación: Windows (Trusted Connection)")
    print()
    test_connection()