# Reporte individual de mejora arquitectónica con apoyo de un LLM

## 1. Datos de identificación y versión evaluada

| Dato | Información |
|---|---|
| Nombre de quien entrega | Jose Vladimir Jimenez Valles |
| Grupo y equipo, si aplica | PENDIENTE — completar si la entrega es en equipo |
| Repositorio o copia evaluada | <https://github.com/1affogato/lambda-architecture> |
| Rama | `laboratorio-llm` |
| Commit inicial | `5f55a15` (2026-11-19 21:43:39 -0600) — punto de partida de la implementación; la referencia original del curso es `a2ca335` |
| Commit final | `f9fe305` (mejora, pruebas y configuración); el commit que agrega este reporte es el siguiente en la rama |
| Fecha de elaboración | 2026-12-04 |
| Agente/modelo y forma de acceso | DeepSeek Harness (DSH), interfaz web, modelo `deepseek-flash`; lectura, escritura y terminal sobre el equipo local |
| Sistema operativo usado | Windows 11 Pro · 10.0.26300 · AMD64 |

---

## 2. Resumen ejecutivo

- **Necesidad o problema observado:** el panel `main_launcher.py` comprobaba siempre PostgreSQL en `localhost:5432`, pero el PostgreSQL del proyecto se publica en `5433` (`docker-compose.yml`) y la configuración local usa `DB_PORT=5433`. En `5432` escucha un PostgreSQL 18 ajeno al proyecto. El panel podía mostrar el LED en verde con la base del proyecto apagada: un falso positivo de observabilidad.
- **Mejora propuesta e implementada:** el launcher lee `DB_PORT` desde `.env`, valida el valor y usa ese puerto tanto en la etiqueta como en el chequeo TCP. Se alinearon `.env.example` (5433) y la indicación de Grafana del README (`localhost:5433`). Se añadieron pruebas unitarias del parseo y del chequeo de puerto.
- **Resultado comprobado:** 6 pruebas unitarias pasan; la etiqueta real del launcher es `Postgres (5433)`; con el contenedor detenido el LED queda rojo (`#ef4444`) aunque `5432` siga abierto por el PostgreSQL local; con el contenedor del proyecto arriba queda verde (`#10b981`). La prueba real usó PostgreSQL 15.19, base `medical_iot`, con 263 174 filas en `cardiac_anomalies` y 1 en `vitals_daily_batch`.
- **Limitación más importante:** el chequeo sigue siendo TCP, no una consulta autenticada: si otro proceso ocupara `5433`, el LED podría dar un falso positivo. Solo se probó en Windows 11; no se probó macOS ni Linux.

---

## 3. Estado inicial y alcance

### 3.1 Estado del proyecto antes de intervenir

- **Commit y rama de partida:** rama `laboratorio-llm`, commit `5f55a15` (`docs: actualizacion avance sabado de nuevo jeje`). El análisis original de la arquitectura se hizo sobre `a2ca335` (“Correcion en Readme”).
- **Cambios locales previos que se conservaron:** `docker-compose.yml` tenía dos cambios sin commitear: PostgreSQL de `5432:5432` a `5433:5432` y MLflow con `--serve-artifacts --artifacts-destination /mlruns` para evitar el `PermissionError` del cliente Windows. Se conservaron y se registraron en el commit `b746e92`. La carpeta `tmpxqng5can/` (artefactos temporales de MLflow) quedó sin seguimiento y **no** se incluyó. `.env` está ignorado y no se publicó.
- **Entorno donde se inspeccionó y ejecutó:** Windows 11 Pro 10.0.26300 (AMD64); `venv` con Python 3.12.6; Docker 29.8.2 y Docker Compose 5.6.0; PostgreSQL 18 local escuchando en `5432` (ajeno al proyecto); Docker Desktop detenido al inicio.
- **Comportamiento inicial observado:** con Docker apagado, `socket.create_connection` daba `5432 OPEN` y `5433 CLOSED`; el launcher mostraba la etiqueta `Postgres (5432)`. Por tanto, el LED podía estar verde por el PostgreSQL local aunque el contenedor del proyecto no existiera.

### 3.2 Alcance de la mejora

- **Problema y evidencia:** `docker-compose.yml:36-37` publica `5433:5432`; `.env` usa `DB_PORT=5433`; `main_launcher.py:31` y `:79` usaban `5432` fijo; `.env.example:7` y `README.md:154` seguían en `5432`. La medición de puertos confirmó que `5432` estaba ocupado por `postgres.exe` (PID 6264, PostgreSQL 18) y que `5433` estaba cerrado.
- **Persona, proceso o calidad beneficiada:** quien opera la demo desde el launcher, quien prepara el entorno por primera vez y quien diagnostica fallos. Beneficia observabilidad y reproducibilidad.
- **Qué sí incluye:** lectura de `DB_PORT` desde `.env`, validación del puerto, etiqueta y chequeo dinámicos en el launcher; alineación de `.env.example` y de la indicación de Grafana del README; pruebas unitarias del parseo y del chequeo TCP.
- **Qué queda fuera:** no se toca el mapeo `5433:5432` del compose; no se cambia el esquema de PostgreSQL ni las tablas; no se modifica la API, el sensor, el detector ni el batch; no se añaden healthchecks de Docker; no se sustituye el chequeo TCP por una consulta SQL; no se agrega aprovisionamiento de Grafana.
- **Criterios de aceptación definidos antes de implementar:**
  1. El launcher muestra `Postgres (5433)` y usa ese puerto en el chequeo.
  2. Con Docker apagado y `5432` ocupado por el PostgreSQL local, el LED de PostgreSQL queda rojo.
  3. Con el contenedor del proyecto en `5433`, el LED queda verde en pocos segundos.
  4. Al detener el contenedor, el LED vuelve a rojo.
  5. Sin `.env` o con `DB_PORT` inválido, el launcher no falla y usa `5432` como respaldo.
  6. El arranque y la detención de módulos del launcher no cambian.

### 3.3 Decisión de diseño

| Alternativa considerada | Ventaja | Costo o riesgo | Decisión |
|---|---|---|---|
| Revertir el compose a `5432:5432` | Vuelve a la configuración original | Choca con el PostgreSQL 18 local que ocupa `5432` y deshace un cambio previo que se debe conservar | Descartada |
| Fijar `5433` directamente en el launcher | Cambio de una línea | Repite el problema si el puerto cambia y no alinea `.env.example` ni el README | Descartada |
| Leer `DB_PORT` desde `.env` y validarlo | Una sola fuente de configuración; conserva el cambio previo | Requiere `python-dotenv` (ya era dependencia) y manejar valores inválidos | **Elegida** |
| Parametrizar el compose con `${DB_PORT}:5432` | Una sola variable para compose y aplicación | Toca el mapeo que se decidió conservar y amplía el alcance | Pospuesta |
| Sustituir el chequeo TCP por `SELECT 1` con `psycopg2` | Distingue “puerto abierto” de “base lista” | Agrega conexiones y complejidad; no era el problema inmediato | Pospuesta |

**Decisión final del estudiante/equipo:** conservar el mapeo `5433:5432` y hacer que el launcher lea `DB_PORT` de `.env`; alinear la plantilla y el README para que un entorno nuevo no nazca con `5432`.

**Contratos o límites que se debían preservar:** los nombres y rutas de los seis módulos del launcher; el arranque con `sys.executable -u <script>`; la semántica de `check_port` (TCP con espera de 0.3 s); la independencia de la API, el sensor, el detector y el batch; el valor de respaldo `5432` si falta la configuración.

---

## 4. Arquitectura antes y después

Las tres vistas describen la **versión final** (`f9fe305`) y usan los mismos nombres que el código. La mejora no agrega servicios ni cambia el flujo de datos; cambia la configuración y la observación del launcher.

### 4.1 Vista estática: componentes y dependencias

```mermaid
flowchart LR
  subgraph HOST["Procesos del anfitrión"]
    GUI["main_launcher.py<br/>lee DB_PORT y monitorea"]
    SENSOR["sensor_simulador.py"]
    LAKE["raw_to_datalake.py"]
    DET["anomaly_detector.py"]
    SCH["scheduler.py"]
    PROC["batch_daily_processor.py"]
    API["query_api.py<br/>FastAPI :8000"]
  end

  subgraph DOCKER["Docker Desktop"]
    KAFKA[("Kafka<br/>ecg_raw :9092")]
    PG[("PostgreSQL<br/>medical_iot :5433")]
    MLF[("MLflow<br/>model_ecg :5001")]
    GRAF["Grafana :3000"]
  end

  ENV[(".env<br/>DB_PORT=5433")]

  SENSOR -->|"JSON: patient_id, ecg_value, timestamp"| KAFKA
  KAFKA -->|"consume earliest"| LAKE
  KAFKA -->|"consume latest"| DET
  LAKE -->|"append JSONL"| PROC
  SCH -->|"subprocess"| PROC
  DET -->|"load_model"| MLF
  DET -->|"INSERT"| PG
  PROC -->|"UPSERT"| PG
  API -->|"SELECT"| PG
  GRAF -->|"SQL"| PG
  ENV -.->|"DB_PORT"| GUI
  GUI -.->|"check TCP :5433"| PG
```

| Elemento del diagrama | Responsabilidad observada | Archivo, función o configuración | Cambio realizado |
|---|---|---|---|
| `main_launcher.py` | Arranca/detiene módulos y monitorea servicios | `main_launcher.py` · `LambdaCommandCenter`, `monitor_infrastructure`, `_leer_puerto_postgres` | **Sí:** lee `DB_PORT`, valida y usa 5433 |
| `sensor_simulador.py` | Publica telemetría ECG en Kafka | `data_sources/sensor_simulador.py` · `run_sensor()` | No |
| `raw_to_datalake.py` | Archiva el flujo en JSONL | `streaming/raw_to_datalake.py` · `run_datalake_ingestion()` | No |
| `anomaly_detector.py` | Ventana de 100 + Isolation Forest | `streaming/anomaly_detector.py` · `run_anomaly_detector()` | No |
| `scheduler.py` | Ejecuta el batch cada 60 s | `batch/scheduler.py` · `iniciar_scheduler()` | No |
| `batch_daily_processor.py` | Agrega por paciente y hace UPSERT | `batch/batch_daily_processor.py` · `run_batch_processor()` | No |
| `query_api.py` | API y fusión batch/speed | `serving/query_api.py` · `get_unified_view()` | No |
| Kafka | Bus del flujo crudo | `docker-compose.yml` · `kafka`, tópico `ecg_raw` | No |
| PostgreSQL | Almacén de ambas vistas | `docker-compose.yml` · `postgres`; tablas `cardiac_anomalies`, `vitals_daily_batch` | No |
| MLflow | Registro del modelo | `docker-compose.yml` · `mlflow`; `model_ecg` | No |
| Grafana | Visualización | `docker-compose.yml` · `grafana` | No |
| `.env` | Configuración local | `DB_PORT=5433` | **Sí:** plantilla alineada |

**Descripción y evidencia:** el launcher mantiene su relación de solo observación con PostgreSQL: no consulta tablas, solo abre un socket TCP y pinta el LED. La nueva dependencia es el archivo `.env`, que ya usaban `query_api.py`, `anomaly_detector.py`, `batch_daily_processor.py` y `clean_project.py`. El resto de relaciones no cambió.

### 4.2 Vista física: despliegue y entorno de ejecución

```mermaid
flowchart TB
  subgraph HOST["Windows 11 Pro 10.0.26300 · AMD64"]
    GUI["main_launcher.py<br/>Tkinter"]
    SIM["sensor_simulador.py"]
    LAKE["raw_to_datalake.py"]
    DET["anomaly_detector.py"]
    SCH["scheduler.py"]
    PROC["batch_daily_processor.py"]
    API["query_api.py<br/>uvicorn :8000"]
    VENV["venv Python 3.12.6"]
  end

  subgraph DD["Docker Desktop · motor Linux"]
    K["kafka<br/>:9092 host / :29092 interno"]
    PG["postgres:15<br/>:5433 host / :5432 interno"]
    ML["mlflow<br/>:5001 host / :5000 interno"]
    G["grafana<br/>:3000"]
    INIT["init-kafka<br/>one-shot"]
  end

  SIM -->|"localhost:9092"| K
  LAKE -->|"localhost:9092"| K
  DET -->|"localhost:9092"| K
  DET -->|"localhost:5001"| ML
  DET -->|"localhost:5433"| PG
  PROC -->|"localhost:5433"| PG
  API -->|"localhost:5433"| PG
  G -->|"postgres:5432 (red interna)"| PG
  INIT -->|"crea tópicos"| K
  GUI -.->|"check :5433"| PG
  GUI -.->|"Popen"| SIM
  GUI -.->|"Popen"| DET
  GUI -.->|"Popen"| LAKE
  GUI -.->|"Popen"| SCH
  GUI -.->|"Popen"| API
```

| Nodo o entorno | Elementos que ejecuta/aloja | Tecnología y versión confirmadas | Evidencia o estado |
|---|---|---|---|
| Anfitrión Windows 11 | Launcher, sensor, data lake, detector, scheduler, batch y API | Windows 11 Pro 10.0.26300; Python 3.12.6 en `venv` | `venv\Scripts\python.exe`, `main_launcher.py` |
| Docker Desktop | Kafka, Zookeeper, PostgreSQL, MLflow, Grafana e `init-kafka` | Docker 29.8.2, Compose 5.6.0; `postgres:15` (15.19 real), Kafka/MLflow/Grafana según compose | `docker compose ps`, consulta a `medical_iot` |
| PostgreSQL del proyecto | Tablas `cardiac_anomalies` y `vitals_daily_batch` | PostgreSQL 15.19 (Debian) en contenedor; puerto host 5433 | `select current_database(), version()`; 263 174 y 1 filas |
| PostgreSQL local ajeno | Servicio de otro proyecto | PostgreSQL 18 en `C:\Program Files\PostgreSQL\18\bin\postgres.exe`; puerto 5432 | `Get-NetTCPConnection -State Listen -LocalPort 5432` (PID 6264) |
| Data Lake | Archivos JSONL | Sistema de archivos del anfitrión | `data/datalake/2026-11-05/raw_ecg.jsonl` |

**Descripción, diferencias entre entornos y evidencia:** el launcher corre en el anfitrión y observa el puerto publicado por Docker (`5433`). Grafana corre dentro de Docker y usa `postgres:5432` por la red interna; un cliente en el anfitrión debe usar `localhost:5433`. Docker Desktop estaba apagado al inicio; se inició para la prueba, se levantó `postgres` y al cierre el contenedor quedó detenido. El PostgreSQL 18 local en `5432` es la razón por la que no se debe volver a `5432:5432`.

### 4.3 Vista dinámica: escenario en tiempo de ejecución

**Escenario elegido (ruta modificada):** abrir el launcher y observar el LED de PostgreSQL mientras el contenedor del proyecto está detenido y, después, arriba.

**Resultado esperado:** con `DB_PORT=5433`, el launcher debe consultar `5433`; con el contenedor detenido debe mostrar rojo aunque `5432` esté ocupado; con el contenedor arriba debe mostrar verde.

**Resultado observado:** se obtuvo exactamente eso (ver 5.2): `status=False`/`#ef4444` con el contenedor detenido y `status=True`/`#10b981` con el contenedor arriba, manteniendo `check_port(5432)=True`.

```mermaid
sequenceDiagram
  autonumber
  participant U as Usuario
  participant L as main_launcher.py
  participant E as .env
  participant S as Socket local
  participant P as PostgreSQL (Docker :5433)

  U->>L: inicia el launcher
  L->>E: load_dotenv(BASE_DIR/.env)
  E-->>L: DB_PORT=5433
  L->>L: self.pg_port = 5433
  loop cada 2 s
    L->>S: check_port("localhost", 5433)
    S->>P: TCP connect :5433
    alt contenedor arriba
      P-->>S: acepta la conexión
      S-->>L: True
      L->>L: LED verde (#10b981)
    else contenedor detenido
      S-->>L: False
      L->>L: LED rojo (#ef4444)
    end
  end
```

**Flujo de datos (sin cambios):** una muestra del sensor se publica en Kafka; el Data Lake la archiva con `earliest`; el detector la evalúa con `latest` y una ventana de 100; el scheduler ejecuta el batch cada 60 s y hace UPSERT; la API `/unified/{patient_id}` fusiona batch y speed. La mejora no altera ninguno de estos pasos; solo cambia el puerto que observa el launcher.

### 4.4 Correspondencia y efecto de la mejora

| Elemento o relación modificada | Vista estática | Vista física | Vista dinámica | Evidencia en código/prueba |
|---|---|---|---|---|
| `main_launcher.py` / `self.pg_port` | Nueva dependencia de `.env`; no agrega componentes | La etiqueta y el chequeo pasan a `5433` | El bucle de monitoreo consulta `5433` | `main_launcher.py`; `tests/test_launcher_db_port.py` |
| `PostgreSQL` del proyecto | Sin cambio | Sigue en `5433` host / `5432` interno | Es el destino del chequeo | `docker-compose.yml`; `docker compose ps` |
| `.env.example` | Configuración de ejemplo | Un entorno nuevo nace en `5433` | `load_dotenv` entrega 5433 | `.env.example:8` |
| Flujo sensor → Kafka → Data Lake → detector → batch → API | Sin cambio | Sin cambio | Sin cambio | Código citado en 4.1; no se modificó |

**Coherencia entre las vistas:** el mismo proceso (`main_launcher.py`) que aparece en la vista estática es el que corre en el anfitrión (vista física) y el que ejecuta el bucle de la vista dinámica. El puerto `5433` coincide en el compose, `.env.example`, el README y el chequeo.

**Pendientes o inferencias:** el chequeo TCP no confirma que el servicio sea PostgreSQL ni que la base `medical_iot` exista; solo confirma que alguien acepta conexiones en `5433`. Se propone como siguiente paso un `SELECT 1` con timeout. Tampoco se probó en macOS ni Linux.

---

## 5. Implementación y cuidado de la arquitectura

### 5.1 Cambios realizados

| Archivo | Cambio realizado | Razón | Efecto arquitectónico esperado |
|---|---|---|---|
| `main_launcher.py` | `_leer_puerto_postgres()` lee `DB_PORT`, valida 1–65535 y usa 5432 como respaldo; `self.pg_port` alimenta la etiqueta `Postgres (5433)` y `check_port`; `check_port` pasa a `@staticmethod` | El puerto estaba fijo en 5432 y no coincidía con el compose | El launcher observa el puerto real; no cambia el flujo de datos |
| `.env.example` | `DB_PORT=5433` con comentario | Un entorno nuevo copiaba 5432 y apuntaba al PostgreSQL local | La plantilla coincide con el compose |
| `README.md` | Grafana: `localhost:5433` para el anfitrión; `postgres:5432` para la red interna | La indicación anterior contradecía el mapeo | Documentación ejecutable coherente |
| `tests/test_launcher_db_port.py` | 6 pruebas: parseo válido, faltante, no numérico, fuera de rango; socket abierto/cerrado | No había pruebas del launcher | Regresión cubierta sin Docker |
| `docker-compose.yml` | Cambio previo conservado: `5433:5432` y MLflow con artefactos en `/mlruns` | Evitar el conflicto con PostgreSQL 18 y el `PermissionError` de Windows | Sin cambio adicional; se registra en `b746e92` |

- **Responsabilidad que se mantuvo o se reasignó:** el launcher sigue siendo un orquestador y observador; no asume responsabilidades de base de datos ni de la API. La única responsabilidad nueva es leer y validar una variable de configuración.
- **Interfaces/formato/configuración que se conservaron:** `check_port(host, port)` sigue siendo TCP con 0.3 s; los seis módulos y sus rutas no cambian; `sys.executable -u` se conserva; no se agregaron dependencias (`python-dotenv` ya estaba en `requirements.txt`).
- **Cambios descartados por quedar fuera de alcance:** revertir el compose, fijar 5433 en el código, parametrizar el compose y cambiar el chequeo a SQL.
- **Revisión del diff:** se revisó `git diff b746e92..f9fe305`; `python -m py_compile` y `git diff --check` terminaron sin errores. No se modificaron tablas, API, sensor, detector ni batch.

### 5.2 Pruebas y comprobaciones

| Comando o paso reproducible | Entorno | Resultado esperado | Resultado observado | Evidencia/archivo | Estado |
|---|---|---|---|---|---|
| `.\venv\Scripts\python.exe -m unittest discover -s tests -t . -v` | Windows 11; Python 3.12.6; sin Docker | 6 pruebas OK | `Ran 6 tests ... OK` | `tests/test_launcher_db_port.py` | PASA |
| `python -c "from main_launcher import _leer_puerto_postgres; print(...)"` | Windows; `.env` con 5433 | 5433 | `DB_PORT leido: 5433` | `main_launcher.py` | PASA |
| `LambdaCommandCenter.check_port('localhost', 5432/5433)` con Docker apagado | Windows; PostgreSQL 18 local en 5432 | 5432 True, 5433 False | `check 5432: True`, `check 5433: False` | salida de consola | PASA |
| Instanciar `LambdaCommandCenter` y leer `infra_status` | Windows; Tk 8.6 | `Postgres (5433)` | `etiqueta: ['Postgres (5433)']` | salida de consola | PASA |
| A/B con listener temporal en 5433 | Windows; sin Docker | Rojo sin listener, verde con listener | `status=False fill=#ef4444`; `status=True fill=#10b981` | script temporal de la sesión | PASA |
| `docker compose up -d postgres` + consulta `psycopg2` | Docker 29.8.2; `postgres:15` | Conexión a `medical_iot` y LED verde | PostgreSQL 15.19; 263 174 anomalías; 1 fila batch; `status=True fill=#10b981` | `docker compose ps`; consulta SQL | PASA |
| `docker compose stop postgres` y volver a mirar el launcher | Docker; contenedor detenido | `5433` cerrado y LED rojo | `5433 CLOSED`; `status=False fill=#ef4444` | `docker compose ps`; consola | PASA |
| `DB_PORT=abc` y `_leer_puerto_postgres()` | Windows | Aviso y respaldo 5432 | `[WARN] DB_PORT inválido ('abc'); ... 5432` | consola | PASA |
| `python -m py_compile main_launcher.py tests/test_launcher_db_port.py` | Windows; venv | Sin errores | `exit 0` | consola | PASA |
| `git diff --check` | Git 2.47.1 | Sin errores de espacio | `exit 0` | consola | PASA |

**Nota sobre Docker:** `docker compose` emitió el aviso preexistente de que `version` es obsoleto en el compose; no afecta el arranque. La primera conexión a PostgreSQL falló con “the database system is starting up”; al reintentar quedó lista. Esa espera es del arranque del contenedor, no de la mejora.

### 5.3 Portabilidad y diferencias entre sistemas operativos

- **Problema reproducible:** en Windows 11, el launcher mostraba el LED de PostgreSQL en verde con el stack del proyecto apagado, porque `5432` estaba ocupado por un PostgreSQL 18 local. Comando observado: `Get-NetTCPConnection -State Listen -LocalPort 5432` → PID 6264, `postgres.exe`; `socket.create_connection` → `5432 OPEN`, `5433 CLOSED`.
- **Causa confirmada:** el compose publica `5433:5432`, `.env` usa `DB_PORT=5433`, pero el launcher comprobaba `5432` fijo.
- **Ajuste realizado:** `main_launcher.py` lee `DB_PORT` y valida el valor; `.env.example` y README se alinean.
- **Sistemas/entornos probados:** Windows 11 Pro 10.0.26300, Python 3.12.6, Docker 29.8.2 / Compose 5.6.0, PostgreSQL 15.19 en contenedor y PostgreSQL 18 local. **NO PROBADO:** macOS y Linux.
- **Límite de la afirmación de compatibilidad:** no se certifica que el launcher funcione en otros sistemas; el cambio es de configuración y no debería depender del SO, pero solo se ejecutó en Windows.

| Entorno probado | Versión | Comando/caso | Resultado | Evidencia |
|---|---|---|---|---|
| Windows 11 Pro | 10.0.26300 | Unit tests + launcher + Docker 5433 | PASA | `docs/laboratorio_llm/PRUEBAS.md` |
| macOS / Linux | — | — | NO PROBADO | Sin equipo disponible |

---

## 6. Uso del agente de LLM

| Tarea solicitada | Qué contexto/instrucción le diste | Qué generó o modificó | Qué verificaste y qué corregiste |
|---|---|---|---|
| Exploración y arquitectura | Leer el repositorio real, no el kit; identificar rama, commit y cambios locales; producir vistas estática, física y dinámica | `AVANCE_SABADO.md` con las tres vistas y evidencia | Se contrastaron rutas, funciones y tablas contra el código; se corrigieron referencias de puerto y se marcaron pendientes |
| Diseño de la mejora | Proponer una mejora pequeña con evidencia, alcance y criterios observables | Propuesta de leer `DB_PORT` y alinear `.env.example`/README | Se descartó revertir el compose por el conflicto con PostgreSQL 18 |
| Implementación | Aplicar el cambio mínimo en `main_launcher.py`, `.env.example`, README y pruebas | `_leer_puerto_postgres`, `self.pg_port`, etiqueta dinámica, `@staticmethod`, tests | Se revisó el diff, se ejecutaron pruebas y se corrigió el `EOF` extra de `docker-compose.yml` |
| Pruebas | Ejecutar unitarias y una prueba real con Docker, registrando comandos y salidas | Resultados de 6/6 tests, LED A/B y PostgreSQL 15.19 | Se repitieron las pruebas tras el arranque de Docker; se documentó la espera de “starting up” |
| Documentación | Redactar el reporte individual con las vistas finales y las limitaciones | `REPORTE_INDIVIDUAL.md` y `PRUEBAS.md` | El estudiante debe revisar nombres, grupo y conclusiones antes de entregar |

- **Una sugerencia del agente que acepté:** leer `DB_PORT` en lugar de fijar `5433`, porque conserva la configuración en un solo lugar y no rompe si el puerto cambia.
- **Una sugerencia que adapté o rechacé:** parametrizar el compose con `${DB_PORT}:5432`; se pospuso para no tocar el mapeo que se decidió conservar. También se pospuso el chequeo SQL.
- **Cómo comprobé que el agente trabajó sobre mi repositorio y versión:** `git log` mostró los commits `b746e92` y `f9fe305` en `laboratorio-llm`; los archivos modificados coinciden con el diff revisado; las pruebas se ejecutaron desde `C:\Users\R1057\Desktop\arqui\lambda-architecture`.
- **Información que no se compartió con el agente:** el contenido de `.env` con credenciales; no se imprimieron contraseñas ni se incluyó `.env` en el zip.

---

## 7. Reflexión individual

1. **¿Qué entendiste sobre la arquitectura que no tenías claro antes?** Que el launcher no es solo una GUI: es un componente de observabilidad que replica el estado de los servicios. Su chequeo de puerto es un contrato con el `docker-compose.yml`; si ese contrato se rompe, la primera lectura del sistema es falsa aunque el pipeline esté bien.
2. **¿Qué decisión de diseño tomaste o defendiste personalmente?** Conservar el cambio a `5433` y adaptar el launcher, en lugar de revertir el compose. Revertir habría vuelto a chocar con el PostgreSQL 18 local y habría borrado un ajuste previo necesario para MLflow.
3. **¿Qué evidencia te permite decir que la mejora funciona o qué te impide afirmarlo todavía?** La etiqueta `Postgres (5433)`, las 6 pruebas, el A/B de LED y la prueba real con PostgreSQL 15.19 en `medical_iot`. Lo que impide una afirmación más fuerte es que el chequeo sigue siendo TCP: no autentica ni consulta la base, y no se probó en macOS/Linux.
4. **¿Qué límite o riesgo arquitectónico revisarías en una siguiente iteración?** Sustituir el chequeo TCP por un `SELECT 1` con timeout y credenciales de solo lectura, para distinguir “puerto abierto” de “base lista”. También revisaría el filtro de fecha de `/unified` y el corte de medianoche del scheduler.
5. **¿Qué harías distinto al trabajar con un agente la próxima vez?** Separar desde el inicio el cambio previo del cambio propio en commits distintos, levantar Docker antes de escribir las conclusiones y pedir al agente que muestre la salida exacta de cada prueba, no solo que diga que pasó.

---

## 8. Reproducción y archivos de entrega

1. **Prerrequisitos:** Windows 11, Python 3.12, `venv` del proyecto, Docker Desktop en ejecución y el repositorio en `C:\Users\R1057\Desktop\arqui\lambda-architecture`.
2. **Preparación:** `Copy-Item .env.example .env` y revisar `DB_PORT=5433`; no commitear `.env`.
3. **Directorio y comandos:**
   ```powershell
   cd C:\Users\R1057\Desktop\arqui\lambda-architecture
   docker compose up -d postgres
   .\venv\Scripts\python.exe -m unittest discover -s tests -t . -v
   .\venv\Scripts\python.exe main_launcher.py
   ```
4. **Señal esperada:** la etiqueta `Postgres (5433)` en verde; al ejecutar `docker compose stop postgres`, el LED debe pasar a rojo en pocos segundos.
5. **Detener:** `docker compose stop postgres`; el contenedor queda detenido y los datos persisten en `./data/postgres`.
6. **Límites:** la prueba real necesita la imagen `postgres:15` y el volumen local; no se probó en macOS/Linux. El chequeo TCP no verifica la base.

### Lista de archivos enlazados

- [Código del launcher](../../main_launcher.py)
- [Plantilla de configuración](../../.env.example)
- [README, indicación de Grafana](../../README.md)
- [Pruebas unitarias](../../tests/test_launcher_db_port.py)
- [Propuesta y vistas iniciales](AVANCE_SABADO.md)
- [Evidencias de pruebas](PRUEBAS.md)
- Commit de la mejora: `f9fe305`
- Repositorio público: <https://github.com/1affogato/lambda-architecture>

---

## 9. Lista de revisión antes de entregar

- [x] El reporte identifica el commit final y el entorno realmente usado.
- [x] La vista estática muestra responsabilidades y dependencias rastreables al código.
- [x] La vista física separa los nodos/entornos reales y no confunde componente con contenedor Docker.
- [x] La vista dinámica explica un escenario observable en tiempo de ejecución.
- [x] Las tres vistas describen la misma versión y usan nombres coherentes.
- [x] Cada caja y relación importante tiene evidencia o está marcada como pendiente/inferencia.
- [x] La mejora y sus exclusiones están delimitadas.
- [x] Los criterios de aceptación se relacionan con pruebas ejecutadas.
- [x] Los resultados no probados y las limitaciones se declaran claramente.
- [x] Los cambios previos del repositorio se conservaron y los cambios propios se identifican.
- [ ] Revisé personalmente los diagramas, el diff, las pruebas y las conclusiones.
- [ ] El reporte incluye mi análisis individual aunque la implementación sea compartida.

> **Nota:** las dos últimas casillas quedan para la revisión personal del estudiante; el resto se marcó con la evidencia de la sesión del 2026-12-04.
