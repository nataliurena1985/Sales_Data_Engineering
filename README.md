# Plataforma de Ingeniería de Datos para el Análisis de Ventas

## Descripción del proyecto

Este proyecto consiste en el desarrollo de una plataforma de Ingeniería de Datos orientada a la extracción, transformación, procesamiento y análisis de información de ventas.

El objetivo es construir una arquitectura de datos que integre procesos **Batch y Streaming**, utilizando herramientas del ecosistema Python, SQL Server, Redpanda Cloud, Databricks y Azure.

A partir de cinco archivos CSV correspondientes a una tabla de hechos y cuatro tablas de dimensiones, se desarrollará un pipeline ETL/ELT para procesar, validar, almacenar y transformar los datos, con el propósito de obtener información confiable para el análisis del negocio.

El proyecto contempla la implementación de una arquitectura Medallion (Bronze, Silver y Gold), utilizando Delta Lake como formato de almacenamiento y PySpark para el procesamiento distribuido.

Además, se desarrollará un dashboard interactivo con Streamlit para visualizar indicadores y analizar el comportamiento de las ventas.

---

## Objetivos

- Diseñar e implementar pipelines de datos utilizando Python.
- Realizar procesos de extracción, transformación y carga (ETL).
- Integrar SQL Server como fuente de datos relacional.
- Implementar procesamiento Batch y Streaming.
- Incorporar Redpanda Cloud como plataforma de eventos compatible con el protocolo Kafka.
- Procesar y transformar datos utilizando Databricks y PySpark.
- Implementar una arquitectura Medallion con Delta Lake.
- Desarrollar un dashboard interactivo para el análisis de ventas.
- Utilizar Docker para contenerizar la aplicación y facilitar su ejecución.
- Explorar la integración con servicios de almacenamiento y orquestación de Azure.

---

## Arquitectura del proyecto

La arquitectura contempla dos flujos principales de procesamiento:

### Diagrama en bloques (flujo implementado)

```mermaid
flowchart LR
    U[Usuario / Analista] --> AUTH[auth.py\nLogin]

    subgraph SRC[Fuentes de datos]
        CSV[Archivos CSV\nFactSales + Dimensiones]
        SQL[(SQL Server\nSales_Data)]
        RP[Redpanda Cloud\nventas_stream]
    end

    subgraph ETL[Pipeline ETL - Python / Pandas]
        P[pipeline.py\nOrquestador]
        EX[extract.py\nExtracción]
        TR[transform.py\nTransformación]
        VA[validation.py\nValidación]
        RE[resultado.py\nKPIs / Consolidación]
        LO[src/load.py\nCarga]
        P --> EX --> TR --> VA --> RE --> LO
    end

    subgraph APP[Dashboard - Streamlit]
        HOME[app.py\nInicio + KPIs]
        PAGES[pages/\nVentas · Productos · Tiendas\nCanales · Calidad de Datos]
        STREAM[pages/7_Streaming_Redpanda.py\nEventos en tiempo real]
        HOME --> PAGES
        HOME --> STREAM
    end

    AUTH --> HOME
    CSV --> EX
    SQL --> EX
    LO --> SQL
    SQL --> HOME
    SQL --> PAGES
    RP --> STREAM
```

### 1. Procesamiento Batch

El procesamiento Batch permite cargar y procesar datos históricos a partir de archivos CSV.

Flujo:

1. **Extracción:** lectura de los archivos CSV utilizando Python y Pandas.
2. **Carga inicial:** almacenamiento de los datos en SQL Server.
3. **Transformación:** limpieza, normalización y validación de los datos.
4. **Procesamiento:** transformación de los datos utilizando Databricks y PySpark.
5. **Almacenamiento:** organización de los datos mediante la arquitectura Medallion y Delta Lake.
6. **Visualización:** presentación de indicadores y métricas mediante Streamlit.

### 2. Procesamiento Streaming

El procesamiento Streaming simula la recepción de nuevas ventas en tiempo real con **Redpanda Cloud** (compatible con la API de Kafka).

Flujo implementado:

1. **Generación de eventos:** `evento_ejemplo()` en `src/redpanda.py` crea una venta con la misma estructura de `FactSales`.
2. **Publicación:** `publicar_evento()` envía el JSON al topic `ventas_stream` usando SASL/SCRAM-SHA-256.
3. **Consumo:** `leer_mensajes()` lee los últimos eventos de cada partición sin depender de offsets guardados.
4. **Visualización:** `pages/7_Streaming_Redpanda.py` muestra KPIs, tabla de eventos y su JSON.
5. **Terminal:** `etl/stream_consumer.py --max 10` hace lo mismo fuera de la UI.

Como evolución natural, esos eventos pueden procesarse con Spark Structured Streaming y persistirse en tablas Delta (fase planeada).

---

## Arquitectura Medallion

Se implementará una arquitectura Medallion para organizar los datos en diferentes niveles de procesamiento.

### Bronze – Datos originales

- Almacenamiento de los datos recibidos desde las fuentes.
- Conservación de los datos originales.
- Registro de información de carga y trazabilidad.

### Silver – Datos limpios y transformados

- Limpieza y normalización.
- Validación de datos.
- Tratamiento de valores nulos y duplicados.
- Integración entre tablas de hechos y dimensiones.
- Aplicación de reglas de calidad.

### Gold – Datos analíticos

- Generación de tablas orientadas al análisis.
- Cálculo de indicadores de negocio.
- Agregaciones por producto, tienda, canal y período.
- Preparación de datasets para dashboards y reportes.

---

## Fuentes de datos

El proyecto utiliza cinco archivos CSV:

| Archivo | Descripción |
|---|---|
| FactSales.csv | Tabla de hechos de ventas |
| DimCalendar.csv | Dimensión calendario |
| DimChannel.csv | Dimensión canales de venta |
| DimProduct.csv | Dimensión productos |
| DimStores.csv | Dimensión tiendas |

Los archivos representan un modelo dimensional compuesto por una tabla de hechos y cuatro dimensiones.

---

## Tecnologías utilizadas

| Tecnología | Aplicación en el proyecto |
|---|---|
| Python | Desarrollo de pipelines y lógica de procesamiento |
| Pandas | Lectura y transformación de archivos CSV |
| SQLAlchemy | Conexión entre Python y SQL Server |
| SQL Server | Base de datos relacional |
| Streamlit | Desarrollo del dashboard interactivo |
| Redpanda Cloud | Gestión y publicación de eventos Streaming |
| Kafka API | Protocolo de comunicación con Redpanda |
| Databricks | Plataforma de procesamiento de datos |
| PySpark | Procesamiento distribuido |
| Spark Structured Streaming | Procesamiento de eventos en tiempo real |
| Delta Lake | Almacenamiento de datos en formato Delta |
| Docker | Contenerización de la aplicación |
| Docker Compose | Configuración de servicios en contenedores |
| Azure Data Lake Storage Gen2 | Almacenamiento de datos en la nube (integración planificada) |
| Azure Data Factory | Orquestación de pipelines (integración planificada) |
| Git y GitHub | Control de versiones y documentación |

---

## Estructura del proyecto

```text
Sales_Data_Engineering/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── etl/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   ├── validation.py
│   ├── load.py
│   └── pipeline.py
│
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── demo_data.py
│   ├── load.py
│   ├── supabase_db.py
│   └── redpanda.py
│
├── kafka/
│   └── producer.py
│
├── databricks/
│   ├── 01_bronze.py
│   ├── 02_silver.py
│   └── 03_gold.py
│
├── pages/
│   ├── 1_Ventas.py
│   ├── 2_Productos.py
│   ├── 3_Tiendas.py
│   ├── 4_Canales.py
│   ├── 5_Calidad_Datos.py
│   ├── 6_Accesos_Supabase.py
│   └── 7_Streaming_Redpanda.py
│
├── docker/
│   └── Dockerfile
│
├── .env.example
├── .gitignore
├── .dockerignore
├── app.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

*La estructura representa la organización objetivo del proyecto y se irá completando durante el desarrollo.*

---

## Procesamiento ETL

El proceso ETL estará dividido en módulos para facilitar el mantenimiento y la reutilización del código.

### Diagrama en bloques del flujo del proceso

```mermaid
flowchart TD
    A[Inicio] --> B[Extract / Extracción\nCSV o SQL Server]
    B --> C[Transform / Transformación\nLimpieza, normalización, tipos, duplicados]
    C --> D[Validation / Validación\nNulos, duplicados, columnas requeridas]
    D --> E{¿Calidad OK?}
    E -- Sí --> F[Resultado / Consolidación\nKPIs y tablas analíticas]
    F --> G[Load / Carga\nTablas resultado en SQL Server]
    G --> H[Visualización\nDashboard Streamlit]
    H --> I[Fin]
    E -- No --> J[Reporte de calidad\nRevisión / corrección de datos]
    J --> C
```

### Extract – Extracción

- Lectura de los archivos CSV.
- Extracción de información desde SQL Server.
- Identificación de las fuentes de datos.

### Transform – Transformación

- Limpieza de registros.
- Normalización de formatos.
- Tratamiento de valores nulos.
- Eliminación o identificación de duplicados.
- Integración de tablas.
- Aplicación de reglas de negocio.

### Validation – Validación

- Control de integridad de los datos.
- Validación de campos obligatorios.
- Detección de registros inconsistentes.
- Verificación de claves y relaciones entre dimensiones y hechos.

### Load – Carga

- Carga de datos en SQL Server.
- Escritura de datos en tablas Delta.
- Organización de información según las capas Bronze, Silver y Gold.

---

## Dashboard de ventas

Se desarrollará una aplicación interactiva utilizando Streamlit para consultar y analizar la información procesada.

El dashboard contemplará:

- Total de ventas.
- Cantidad de operaciones.
- Análisis de ventas por período.
- Ventas por producto.
- Ventas por tienda.
- Ventas por canal.
- Indicadores de calidad de datos.
- Visualización de resultados de los procesos de carga.

---

## Docker

Docker se utilizará para contenerizar la aplicación Streamlit y sus dependencias.

Archivos principales:

- `Dockerfile`: define la construcción de la imagen de la aplicación.
- `docker-compose.yml`: permite configurar y ejecutar los servicios que formen parte del entorno local.
- `.dockerignore`: excluye archivos innecesarios durante la construcción de la imagen.

El objetivo es facilitar la ejecución y reproducción del entorno de desarrollo.

### Uso práctico

Requiere **Docker Desktop** instalado. Desde la carpeta del proyecto:

```powershell
docker compose up --build
```

Abrir `http://localhost:8501`. Para detener:

```powershell
docker compose down
```

Para ver logs:

```powershell
docker compose logs -f
```

**Nota sobre las bases de datos:** el contenedor corre por defecto en **modo demo** (`DEMO_MODE=true`) porque así es portable y no depende del SQL Server local. Supabase se usa igual, ya que es una API en la nube y las credenciales se pasan por `.env`.

Para conectar el contenedor a un SQL Server real hace falta:
- `DB_HOST=host.docker.internal` (en vez de `.`, porque `localhost` dentro del contenedor es el contenedor).
- Usar **autenticación SQL** (`DB_USER` / `DB_PASSWORD`). Windows Authentication no funciona desde un contenedor Linux.
- Agregar `pyodbc` y el driver `msodbcsql18` al `Dockerfile` (la imagen base no los incluye para mantener la build liviana).

Todo eso se puede configurar en `docker-compose.yml` sin modificar el `.env` local que usás con `streamlit run app.py`.

---

## Streaming con Redpanda

Redpanda Cloud se usa como **fuente de eventos en tiempo real**. El topic por defecto es `ventas_stream`.

```mermaid
flowchart LR
    P[Productor Python\nevento_ejemplo] --> R[(Redpanda Cloud\nventas_stream)]
    R --> C[Consumer Python\netl/stream_consumer.py]
    C --> S[(Supabase\nventas_tiempo_real)]
    S --> D[Streamlit\nDashboard en tiempo real]
```

Configuración (en `.env` local o en Secrets de Streamlit Cloud):

```text
REDPANDA_BROKER=<bootstrap server exacto:9092>
REDPANDA_USER=<usuario>
REDPANDA_PASSWORD=<password>
REDPANDA_MECHANISM=SCRAM-SHA-256
REDPANDA_TOPIC=ventas_stream
```

Antes de usarlo, ejecutar `supabase/schema.sql` en el SQL Editor para crear `public.ventas_tiempo_real`.

Comandos:

```powershell
python etl/stream_consumer.py --simular 5        # eventos locales -> Supabase (sin Redpanda)
python etl/stream_consumer.py --publicar 3       # publicar en Redpanda
python etl/stream_consumer.py --max 10 --guardar # consumir y guardar en Supabase
```

Dashboard: menú lateral → **Ventas en Tiempo Real**. Muestra KPIs, ventas por tienda y últimas operaciones con `@st.fragment(run_every="3s")`, es decir, **solo se actualiza ese bloque** cada 3 segundos (no se recarga toda la app con `st.rerun()`).

Detalles técnicos:

- Cliente: `confluent-kafka` (incluye `librdkafka`, sin dependencias del sistema).
- Seguridad: `SASL_SSL` + `SCRAM-SHA-256`.
- El consumer usa `assign()` sobre el último offset de cada partición, así que siempre trae los eventos más recientes sin depender de offsets guardados.
- `monto = precio * cantidad` se calcula en `normalizar_venta()`; el `id` nunca se inserta porque es `GENERATED ALWAYS`.
- Si el broker no resuelve DNS, copiar el **bootstrap server** exacto desde Redpanda Cloud → *Cluster → Connection*.
- Las credenciales **nunca** se escriben en el código ni se suben a GitHub (`.env` está en `.gitignore`).

---

## Seguridad y configuración

Las credenciales y parámetros de conexión se gestionarán mediante variables de entorno.

Se utilizará un archivo `.env` para la configuración local y un archivo `.env.example` como plantilla.

Las credenciales reales no se incluirán en el repositorio.

---

## Etapas de desarrollo

El proyecto se desarrollará progresivamente:

- [ ] Configuración del entorno Python.
- [ ] Conexión de Python con SQL Server.
- [ ] Lectura de los cinco archivos CSV.
- [ ] Desarrollo del pipeline ETL con Pandas.
- [ ] Validación y control de calidad de datos.
- [ ] Carga y consulta de información en SQL Server.
- [ ] Desarrollo del dashboard con Streamlit.
- [ ] Contenerización de la aplicación con Docker.
- [ ] Configuración de Redpanda Cloud.
- [ ] Desarrollo de un productor de eventos con Python.
- [ ] Integración de Databricks y PySpark.
- [ ] Implementación de Spark Structured Streaming.
- [ ] Desarrollo de las capas Bronze, Silver y Gold.
- [ ] Almacenamiento con Delta Lake.
- [ ] Integración con Azure Data Lake Storage Gen2.
- [ ] Orquestación de procesos con Azure Data Factory.

---

## Ejecución del proyecto

### 1. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
cd Sales_Data_Engineering
```

### 2. Crear un entorno virtual

```bash
python -m venv venv
```

Activar el entorno virtual en Windows:

```bash
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear el archivo `.env` a partir de `.env.example` y completar los parámetros de conexión correspondientes.

### 5. Ejecutar Streamlit

```bash
streamlit run app.py
```

*La ejecución requiere que la configuración de SQL Server y las dependencias correspondientes estén disponibles.*

---

## Próximas mejoras

- Incorporar pruebas unitarias y de integración.
- Implementar logging y monitoreo de pipelines.
- Automatizar cargas incrementales.
- Incorporar controles avanzados de calidad de datos.
- Implementar estrategias de manejo de errores y reintentos.
- Incorporar orquestación y monitoreo de procesos.
- Mejorar la documentación técnica y funcional.

---

## Autora

Proyecto desarrollado como portfolio de Ingeniería de Datos, con el objetivo de aplicar herramientas y tecnologías utilizadas en arquitecturas modernas de procesamiento y análisis de datos.