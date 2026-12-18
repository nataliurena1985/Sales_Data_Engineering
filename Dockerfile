FROM python:3.10-slim

# Evita buffers y archivos .pyc dentro de la imagen
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Dependencias Python.
# No instalamos pyodbc ni el driver ODBC: el contenedor corre en modo demo (CSV)
# y así la build es portable y no depende de repositorios de Microsoft.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8501", \
     "--server.headless=true"]
