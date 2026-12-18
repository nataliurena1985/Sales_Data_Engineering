# Guion de entrevista (Soflex) - Proyecto Sales Data

## 1) Pitch de 30-45 segundos
"Desarrollé `Sales Data`, una plataforma de ingeniería de datos para análisis de ventas. Construí un flujo ETL en Python que extrae datos desde CSV/SQL Server, los transforma y valida (calidad, nulos, duplicados, tipos) y deja datasets listos para análisis. La información se consulta desde una app en Streamlit con páginas por dominio (ventas, productos, tiendas, canales) y un módulo de calidad de datos. La conexión a SQL Server la resolví con SQLAlchemy + pyodbc usando variables de entorno. El objetivo del proyecto es mostrar una base sólida de pipeline, modelado analítico y visualización, y está preparado para escalar a una arquitectura Medallion con Databricks/Spark, streaming con Redpanda/Kafka y orquestación en Azure."

## 2) Cómo mapear el proyecto a lo que pide Soflex
- **Ingeniería / Sistemas / afines + soluciones informáticas:** diseño de una solución end-to-end (ingesta, procesamiento, persistencia, visualización) con estructura modular.
- **Lectura de documentación técnica en inglés:** uso de documentación de SQLAlchemy/Streamlit/pandas/ODBC (mencionar que se consultó en inglés para configurar driver, conexión y buenas prácticas).
- **Python / SQL:** núcleo del proyecto (ETL + consultas SQL Server + métricas).
- **SQL Server:** fuente relacional y consultas analíticas; conexión con autenticación Windows/SQL por `.env`.
- **GitHub / control de versiones:** proyecto versionado y organizado por módulos (`etl/`, `src/`, `pages/`).
- **Docker (deseable):** siguiente paso natural (ya contemplado en README; fácil de agregar Dockerfile para la app Streamlit).
- **Angular/JS/TS/PHP/Golang/Elasticsearch (no requerido todo):** ser honesta: fuerte en Python/SQL/Streamlit; con base para aprender rápido el stack web. Ejemplo: la UI la resolví en Streamlit, pero entiendo el concepto de frontend-backend y consumo de datos.
- **Claude Code / IA para programar:** usarlo para acelerar scaffolding, refactors, documentación y revisión, manteniendo criterio técnico (validar queries, probar conexión, revisar resultados).

## 3) Recorrido técnico (2-4 minutos)
### Arquitectura (simple y clara)
- `app.py`: punto de entrada de Streamlit + login + métricas generales.
- `auth.py` / `usuarios.py`: control de acceso básico (demo) para proteger el dashboard.
- `src/database.py`: configuración de conexión a SQL Server (SQLAlchemy + pyodbc, `.env`).
- `src/load.py`: carga de DataFrames a SQL (capa de persistencia).
- `etl/extract.py`: extracción desde CSV o SQL.
- `etl/transform.py`: limpieza/normalización (tipos, duplicados, nombres de columnas).
- `etl/validation.py`: controles de calidad (nulos, duplicados, columnas requeridas).
- `etl/resultado.py`: consolidación de resultados/KPIs (base para capa Gold).
- `etl/pipeline.py`: orquesta el flujo completo.
- `pages/`: vistas del dashboard (Ventas, Productos, Tiendas, Canales, Calidad de Datos).

### Flujo de datos
1. **Extract:** leo CSV o tabla SQL (`FactSales`/dimensiones).
2. **Transform:** normalizo columnas y tipos, remuevo duplicados.
3. **Validate:** chequeo estructura y calidad (nulos/duplicados/campos obligatorios).
4. **Load:** dejo resultados en tablas destino (o DataFrames para análisis).
5. **Visualize:** Streamlit muestra KPIs y tablas para análisis.

## 4) Decisiones técnicas (para sonar criteriosa)
- **SQLAlchemy + pyodbc:** desacopla la app del detalle de conexión y facilita reutilizar el engine.
- **Variables de entorno (`.env`):** evito credenciales hardcodeadas.
- **Separación por módulos ETL:** facilita mantenimiento, pruebas y escalado.
- **Validación de datos antes de cargar:** evita propagar errores a reportes.
- **Streamlit multipage:** entrega rápida de valor para stakeholders (dashboard funcional).
- **`st.cache_data`:** reduce costo de consultas repetidas en la demo.

## 5) Problemas reales que podés mencionar (y cómo los resolviste)
- Configuración del driver ODBC y autenticación Windows en SQL Server (Trusted Connection).
- Diferencias entre entorno local y dependencias (ODBC driver instalado).
- Diseño de una estructura de proyecto escalable (pasar de script a módulos ETL).
- Calidad de datos: nulos, duplicados y tipos inconsistentes en cargas CSV.

## 6) Preguntas típicas de entrevista (con respuestas cortas)
**¿Qué hace tu ETL?**  
Extrae datos (CSV/SQL), transforma/limpia, valida calidad y carga resultados para análisis.

**¿Cómo asegurás calidad de datos?**  
Checks de nulos, duplicados, columnas requeridas y tipos; reporte de calidad antes de cargar.

**¿Por qué SQL Server?**  
Es una fuente relacional común en empresas; me permitió practicar conexión, SQL y modelado dimensional.

**¿Qué harías en producción?**  
Logging, tests, manejo de errores/reintentos, cargas incrementales, secretos seguros, CI/CD y orquestación (Airflow/ADF).

**¿Cómo escalarías este proyecto?**  
Arquitectura Medallion (Bronze/Silver/Gold), PySpark/Databricks para volumen, Redpanda/Kafka para streaming, y almacenamiento en Delta/ADLS.

**¿Qué parte harías con frontend/back separado?**  
API (FastAPI/.NET/Node) para servicios y un frontend (Angular) consumiendo endpoints; hoy Streamlit cumple el rol de prototipo analítico.

**¿Usaste IA?**  
Sí, como asistente para acelerar boilerplate y documentación; las decisiones y validaciones técnicas las hago yo (SQL, datos, pruebas).

## 7) Preguntas inteligentes para hacerle a Soflex (muestran interés)
- ¿El equipo trabaja más en frontend, backend o integraciones end-to-end?
- ¿Cómo está organizado el stack actual (por ejemplo Angular + qué backend/DB usan más)?
- ¿Qué prácticas usan para calidad (code review, testing, CI/CD)?
- ¿Cómo manejan la integración con sistemas de geolocalización/despacho/tiempo real?
- ¿Qué esperan de un perfil trainee/junior en los primeros 3 meses?

## 8) Si te piden mostrar el proyecto (demo de 3 minutos)
1. Mostrar estructura de carpetas (`etl/`, `src/`, `pages/`).
2. Explicar `src/database.py` (conexión segura por `.env`).
3. Mostrar `etl/pipeline.py` y explicar Extract/Transform/Validate/Load.
4. Abrir Streamlit (`app.py`) y recorrer una página + "Calidad de Datos".
5. Cerrar con "qué mejoraría": tests, Docker, incremental load y logging.

## 9) Honestidad estratégica (importante)
- No decir que dominás todo el stack de la vacante.
- Sí decir: "tengo base sólida en Python/SQL y ya trabajé la estructura de un producto de datos; aprendo rápido y puedo adaptarme a Angular/servicios backend del equipo".
- Enfatizar criterio técnico, resolución de problemas y ganas de aprender.
