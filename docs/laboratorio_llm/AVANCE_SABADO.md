# Avance del sábado · propuesta de mejora y arquitectura inicial

> **Borrador de trabajo.** Documento elaborado con apoyo del agente a partir de la inspección del repositorio el **19/11/2026**. Las comprobaciones marcadas como *observadas* se ejecutaron en esa sesión; las marcadas como *PENDIENTE* no. El estudiante debe revisar nombres, datos y decisiones antes de entregar.

| Campo | Valor |
|---|---|
| Fecha de elaboración | 19/11/2026 |
| Entrega | Sábado 21/11/2026 |
| Estado | Arquitectura inicial + propuesta; **sin implementar** |

---

## 1. Identificación y estado de partida

| Dato | Información |
|---|---|
| Nombre | **PENDIENTE — completar antes de entregar** |
| Grupo/equipo | **PENDIENTE — completar antes de entregar** |
| Repositorio/ruta de trabajo | `C:\Users\R1057\Desktop\arqui\lambda-architecture` |
| Origen configurado | `https://github.com/jrruiz68/lambda-architecture` (repositorio de la asignatura; **no** es un fork propio, por lo que no se debe hacer `push` a `origin`) |
| Rama y commit inicial | `master` · `a2ca3352d23c54177fd803e36bf2fa8d7bb72abf` · “Correcion en Readme” |
| Sistema operativo y versión | Windows 11 Pro · 10.0.26300 · AMD64 |
| Agente y forma de acceso | DeepSeek Harness (DSH), interfaz web, con lectura, escritura y terminal sobre el equipo local |
| Cambios locales previos | `docker-compose.yml` modificado (2 cambios funcionales) y `tmpxqng5can/` sin seguimiento. Detalle en **1.3** |

### 1.1 Conexión del agente y capacidades comprobadas

La sesión se abrió inicialmente en `C:\Users\R1057\Desktop\lambda-arqui`, una carpeta que solo contiene `Kit_Lambda_LLM` (manual y plantillas). **El repositorio no estaba en esa ruta.** Se localizó en `C:\Users\R1057\Desktop\arqui\lambda-architecture` y se verificó la lectura directamente sobre esa copia.

| Capacidad | Resultado | Evidencia o límite observado |
|---|---|---|
| Lectura de archivos | Sí | Se leyó `README.md`, `docker-compose.yml`, `requirements.txt`, `.env.example` y los módulos del pipeline. Se localizó la ruta real `GET /unified/{patient_id}` en `serving/query_api.py:120-169`. |
| Búsqueda en el proyecto | Sí | Se usaron búsquedas por patrón para localizar referencias a `5432`, `5433`, `DB_PORT`, `earliest`, `latest` y nombres de tablas. |
| Escritura | Sí | Se creó este archivo en `docs/laboratorio_llm/AVANCE_SABADO.md`. |
| Terminal | Sí, con una salvedad | La terminal integrada falló al iniciar bajo el confinamiento del espacio de trabajo con código `3221225794` (`0xC0000142`); con acceso completo arrancó correctamente (`pwsh 7.6.10`, `git 2.47.1`, Python 3.12.6). Se documenta como límite del entorno, no del repositorio. |
| Ubicación de ejecución | Equipo local (Windows) | Los comandos se ejecutaron en el anfitrión, no en WSL ni en un contenedor. El intérprete del proyecto es `venv\Scripts\python.exe` (3.12.6). |
| Docker | Cliente disponible; daemon detenido | `docker --version` → 29.8.2; `docker compose version` → v5.6.0. `docker ps` falló porque Docker Desktop no estaba en ejecución. |
| Git | Solo lectura | Se usaron `status`, `branch`, `log`, `diff` y `remote` con `--no-optional-locks`. **No se ejecutó `add`, `commit`, `branch`, `checkout`, `push` ni `stash`.** |

**Comprobación de lectura (no solo declarativa):** se abrió `serving/query_api.py` y se confirmó que la función `get_unified_view(patient_id: str)` existe y consulta las tablas `vitals_daily_batch` y `cardiac_anomalies`. También se verificó que `streaming/raw_to_datalake.py` usa `auto_offset_reset='earliest'` y `group_id='datalake-group'`, y que `streaming/anomaly_detector.py` usa `auto_offset_reset='latest'` y una ventana de 100 muestras.

### 1.2 Rama, commit y estado real del repositorio

Comandos de solo lectura ejecutados y resultado:

```text
$ git branch -vv
* master a2ca335 [origin/master] Correcion en Readme

$ git log --oneline -5
a2ca335 Correcion en Readme
7088288 Documentacion y script para limpiar proyecto
49cac82 refactor: optimizar speed layer, sincronizar telemetria y limpiar git tracking
cbde6db Actualizacion de Readme
e310e1f Cambios pedidos en sistema

$ git status --short   # al inicio de la revisión
 M docker-compose.yml
?? tmpxqng5can/
```

El archivo `.git/logs/HEAD` contiene **una sola entrada**, la del `clone` inicial sobre `a2ca3352d23c54177fd803e36bf2fa8d7bb72abf`. No hay commits ni cambios de rama posteriores al clonado. Por tanto, el punto de partida efectivo es el commit de referencia del manual, con dos modificaciones locales en `docker-compose.yml`.

Al cierre de esta revisión, `git status --short` agrega `?? docs/laboratorio_llm/`, la carpeta nueva con este documento; el único archivo versionado modificado sigue siendo `docker-compose.yml`.

### 1.3 Cambios locales previos que se deben conservar

| Archivo / estado | Cambio observado | Decisión |
|---|---|---|
| `docker-compose.yml` (modificado) | PostgreSQL: `"5432:5432"` → `"5433:5432"` | **Conservar.** El puerto 5432 del anfitrión está ocupado por un PostgreSQL 18 local ajeno al proyecto (ver 3). **Inferencia:** el cambio evita esa colisión; no hay un mensaje del autor que lo confirme. |
| `docker-compose.yml` (modificado) | MLflow: `--default-artifact-root ./mlruns` → `--serve-artifacts --artifacts-destination /mlruns`, con comentario explicativo | **Conservar.** El propio comentario documenta que, sin esto, el cliente Windows recibía la ruta interna `/mlruns` y fallaba con `PermissionError` al registrar el modelo. |
| `docker-compose.yml` (modificado) | Salto de línea final | Conservar; no tiene efecto funcional. |
| `tmpxqng5can/` (sin seguimiento) | Artefactos temporales de MLflow: `MLmodel`, `model.pkl` (715 485 bytes), `conda.yaml`, `python_env.yaml`, `requirements.txt`, `registered_model_meta` | **No commitear.** Es un residuo de una descarga/registro de modelo; conviene decidir después si se elimina o se ignora. No se borró en esta sesión. |
| `.env` (ignorado por `.gitignore`) | `DB_PORT=5433`, credenciales locales | **No commitear.** Contiene datos sensibles; no se imprimieron valores de contraseña. |
| `data/datalake/`, `data/postgres/`, `batch/mlruns/`, `batch/mlflow.db`, `venv/` (ignorados) | Estado generado por ejecuciones previas | No forman parte del entregable. Se conservan para no perder evidencia local. |

**Regla de trabajo:** la mejora propuesta **no revierte** el cambio a 5433; se adapta a él. Cualquier `git add` debe hacerse por archivo revisado, nunca con `git add .`.

---

## 2. Arquitectura actual antes del cambio

Los diagramas describen el commit `a2ca335` más los dos cambios locales de `docker-compose.yml`. No se dibuja ningún componente que no tenga respaldo en código o configuración. Lo que no se pudo confirmar se marca **PENDIENTE**.

### 2.1 Vista estática · módulos, responsabilidades e interfaces

```mermaid
flowchart LR
  subgraph FUENTE["Fuente de datos"]
    RAW[("data/raw/100<br/>MIT-BIH")]
    SIM["sensor_simulador.py<br/>run_sensor()"]
  end

  subgraph INGESTA["Ingesta"]
    KAFKA[("Kafka<br/>tópico ecg_raw")]
  end

  subgraph SPEED["Speed Layer"]
    DET["anomaly_detector.py<br/>ventana deslizante de 100"]
  end

  subgraph BATCH["Batch Layer"]
    LAKE["raw_to_datalake.py<br/>grupo datalake-group"]
    DL[("Data Lake<br/>JSONL por día")]
    SCH["scheduler.py<br/>ciclo cada 60 s"]
    PROC["batch_daily_processor.py<br/>agregación por paciente"]
  end

  subgraph MLOPS["MLOps"]
    TRAIN["train_model.py<br/>IsolationForest"]
    MLF[("MLflow<br/>modelo model_ecg")]
  end

  subgraph SERVING["Serving Layer"]
    PG[("PostgreSQL<br/>medical_iot")]
    API["query_api.py<br/>FastAPI :8000"]
    GRAF["Grafana :3000"]
  end

  subgraph OPERACION["Operación"]
    GUI["main_launcher.py<br/>Tkinter"]
  end

  CLIENTE["Cliente HTTP"]

  RAW --> SIM
  SIM -->|"JSON: patient_id, ecg_value, timestamp"| KAFKA
  KAFKA -->|"consume latest"| DET
  KAFKA -->|"consume earliest"| LAKE
  LAKE -->|"append-only"| DL
  DL -->|"lee el día"| PROC
  SCH -->|"subprocess"| PROC
  PROC -->|"UPSERT"| PG
  DET -->|"INSERT"| PG
  DET -->|"load_model"| MLF
  TRAIN -->|"log_model / register"| MLF
  TRAIN -->|"rdrecord"| RAW
  API -->|"SELECT"| PG
  CLIENTE -->|"GET /unified/:patient_id"| API
  GRAF -->|"SQL"| PG
  GUI -.->|"Popen: sensor"| SIM
  GUI -.->|"Popen: detector"| DET
  GUI -.->|"Popen: data lake"| LAKE
  GUI -.->|"Popen: scheduler"| SCH
  GUI -.->|"Popen: API"| API
```

**Tabla de elementos, responsabilidades e interfaces**

| Elemento | Responsabilidad | Archivo / función | Entrada | Salida |
|---|---|---|---|---|
| Sensor simulado | Recorre la señal de un registro WFDB y publica telemetría continua | `data_sources/sensor_simulador.py` · `run_sensor()` | `data/raw/100` (WFDB), `patient_id` | Mensajes JSON en Kafka |
| Broker Kafka | Buffer distribuido del flujo crudo | `docker-compose.yml` · servicio `kafka`; tópico `ecg_raw` | Mensajes del sensor | Mensajes para consumidores |
| Ingesta al Data Lake | Archiva cada mensaje sin pérdida | `streaming/raw_to_datalake.py` · `run_datalake_ingestion()` | Kafka (`earliest`, grupo `datalake-group`) | Línea JSON en `data/datalake/<fecha>/raw_ecg.jsonl` |
| Data Lake | Maestro inmutable, particionado por día | `data/datalake/` (sistema de archivos) | Líneas JSON | Archivo append-only |
| Detector Speed | Detecta anomalías con ventana de 100 y modelo de MLflow | `streaming/anomaly_detector.py` · `run_anomaly_detector()` | Kafka (`latest`), modelo `model_ecg` | `INSERT` en `cardiac_anomalies` |
| Entrenamiento | Entrena IsolationForest y registra el modelo | `batch/train_model.py` · `train()` | `data/raw/100`, `MLFLOW_URI` | Run y modelo `model_ecg` en MLflow |
| MLflow | Registro y versionado del modelo | `docker-compose.yml` · servicio `mlflow` | Artefactos del entrenamiento | URI `models:/model_ecg/...` |
| Scheduler | Ejecuta el batch cada 60 s | `batch/scheduler.py` · `iniciar_scheduler()` | Reloj del sistema | Subproceso `batch_daily_processor.py` |
| Procesador batch | Agrega por paciente y consolida la verdad histórica | `batch/batch_daily_processor.py` · `run_batch_processor()` | JSONL del día | `UPSERT` en `vitals_daily_batch` |
| PostgreSQL | Almacén relacional de ambas vistas | `docker-compose.yml` · servicio `postgres`; tablas `cardiac_anomalies`, `vitals_daily_batch` | Filas de Speed y Batch | Filas consultables |
| Query API | Expone y fusiona las dos capas | `serving/query_api.py` · `get_unified_view()` | Peticiones HTTP | JSON `clinical_view` |
| Grafana | Visualización de telemetría y históricos | `docker-compose.yml` · servicio `grafana`; consultas SQL del README | SQL directo a PostgreSQL | Paneles |
| Launcher | Arranca y detiene los procesos del pipeline | `main_launcher.py` · `start_proc()` / `stop_proc()` | Clic del usuario | Subprocesos `sys.executable -u <script>` |
| Limpieza | Reinicia datos generados sin tocar `data/raw/` | `clean_project.py` | Confirmación del usuario | Data Lake, tablas, MLflow y tópicos limpios |
| `init-kafka` | Crea los tópicos al levantar la infraestructura | `docker-compose.yml` · servicio `init-kafka` | Arranque de Compose | Tópicos `vital_signs` y `ecg_raw` |

**Evidencia en archivos/funciones**

- El sensor arma el payload con `patient_id`, `ecg_value` y `timestamp`, y lo envía con `producer.send(TOPIC_NAME, payload)` (`data_sources/sensor_simulador.py:59-66`).
- El detector crea un `deque(maxlen=WINDOW_SIZE)` por paciente, predice cuando hay 100 muestras y guarda el resultado (`streaming/anomaly_detector.py:171-190`).
- El Data Lake abre el archivo en modo `'a'` y escribe una línea por mensaje (`streaming/raw_to_datalake.py:50-58`).
- El batch agrupa con `groupby('patient_id')` y calcula conteo, media, máximo y mínimo (`batch/batch_daily_processor.py:48-53`); luego hace `INSERT ... ON CONFLICT ... DO UPDATE` (`:75-84`).
- La API une la tendencia batch de 7 días con las alertas del día (`serving/query_api.py:136-167`).
- El launcher define los seis módulos y los lanza con `subprocess.Popen([sys.executable, "-u", path], ...)` (`main_launcher.py:179-222` y `:367-369`).
- El modelo se registra como `model_ecg` (`batch/train_model.py:58-62`) y se carga dinámicamente por versión (`streaming/anomaly_detector.py:45-62`).

**Observaciones y pendientes**

- El tópico `vital_signs` se crea en `init-kafka`, pero **ningún productor ni consumidor del código actual lo usa**; solo aparece en `clean_project.py` para la purga. No se dibuja como flujo activo. **PENDIENTE:** confirmar si es un remanente o una intención de diseño.
- Grafana no tiene archivo de aprovisionamiento de dashboards en el repositorio; el README describe la configuración manual. **PENDIENTE:** confirmar si el tablero se crea a mano en cada entorno.
- El detector no declara `group_id`; su comportamiento de relectura al reiniciar no se verificó. **PENDIENTE:** confirmar si se desea un grupo estable o si `latest` es suficiente para la demo.
- El `timestamp` se genera con `datetime.now().isoformat()`, sin zona horaria. **PENDIENTE:** verificar cómo lo interpreta PostgreSQL y si afecta el filtro `DATE(timestamp) = today` de `/unified`.

### 2.2 Vista física · entornos y despliegue

La infraestructura se declara en `docker-compose.yml`. **En la sesión del 19/11/2026 Docker Desktop no estaba en ejecución**, por lo que esta vista describe la configuración declarada y el estado esperado, no un stack observado corriendo.

```mermaid
flowchart TB
  subgraph EQUIPO["Equipo físico: Windows 11 Pro 10.0.26300 · AMD64"]
    subgraph HOST["Procesos del anfitrión · venv Python 3.12.6"]
      SIM["sensor_simulador.py"]
      LAKE["raw_to_datalake.py"]
      DET["anomaly_detector.py"]
      SCH["scheduler.py"]
      PROC["batch_daily_processor.py"]
      API["query_api.py · uvicorn :8000"]
      GUI["main_launcher.py · Tkinter"]
      DL[("data/datalake<br/>JSONL")]
      RAW[("data/raw/100")]
    end

    subgraph DD["Docker Desktop · motor Linux"]
      ZK["zookeeper<br/>:2181 interno"]
      K["kafka<br/>:9092 host / :29092 interno"]
      PG["postgres:15<br/>:5433 host / :5432 interno"]
      G["grafana:10.0.0<br/>:3000"]
      ML["mlflow<br/>:5001 host / :5000 interno"]
      INIT["init-kafka<br/>one-shot"]
      VPG[("volumen<br/>./data/postgres")]
      VML[("volúmenes<br/>./batch/mlruns<br/>./batch/mlflow.db")]
    end
  end

  SIM -->|"localhost:9092"| K
  LAKE -->|"localhost:9092"| K
  DET -->|"localhost:9092"| K
  DET -->|"http://localhost:5001"| ML
  DET -->|"localhost:5433"| PG
  PROC -->|"localhost:5433"| PG
  API -->|"localhost:5433"| PG
  G -->|"postgres:5432 (red interna)"| PG
  K --> ZK
  INIT -->|"crea tópicos"| K
  PG --- VPG
  ML --- VML
  GUI -.->|"Popen"| SIM
  GUI -.->|"Popen"| DET
  GUI -.->|"Popen"| LAKE
  GUI -.->|"Popen"| SCH
  GUI -.->|"Popen"| API
  SIM --- RAW
  LAKE --- DL
```

| Elemento | Dónde se ejecuta | Evidencia |
|---|---|---|
| `zookeeper` | Contenedor Docker; puerto 2181 solo en la red interna | `docker-compose.yml:7-11` |
| `kafka` | Contenedor Docker; `9092` publicado al anfitrión, `29092` para la red interna | `docker-compose.yml:13-25` |
| `postgres` | Contenedor Docker; **5433** en el anfitrión → 5432 en el contenedor; volumen `./data/postgres` | `docker-compose.yml:30-39` |
| `grafana` | Contenedor Docker; puerto 3000; depende de `postgres` | `docker-compose.yml:44-51` |
| `mlflow` | Contenedor Docker; **5001** en el anfitrión → 5000 en el contenedor; volúmenes `./batch/mlruns` y `./batch/mlflow.db` | `docker-compose.yml:56-67` |
| `init-kafka` | Contenedor efímero; crea los tópicos y termina | `docker-compose.yml:72-77` |
| Sensor, Data Lake, Detector, Scheduler, Batch, API, Launcher | Procesos del anfitrión con el `venv` del proyecto | README, "Guía de ejecución"; `main_launcher.py:367-369` |
| Data Lake y datos crudos | Sistema de archivos del anfitrión | `data/datalake/`, `data/raw/` |
| Cliente HTTP / Grafana | El cliente HTTP es externo; Grafana corre en Docker y llega a PostgreSQL por la red interna | `serving/query_api.py`; README, sección Grafana |

**Estado observado del entorno**

- `docker ps` no pudo conectarse al daemon: `failed to connect to the docker API ... dockerDesktopLinuxEngine ... The system cannot find the file specified.` → Docker Desktop estaba detenido.
- Puertos del proyecto: `3000` cerrado, `5001` cerrado, `5433` cerrado, `8000` cerrado, `9092` cerrado.
- Puerto `5432`: **abierto**, atendido por `postgres.exe` (PID 6264) de una instalación local `C:\Program Files\PostgreSQL\18\bin\postgres.exe`, ajena al stack de Docker.
- `data/postgres/` existe (volumen local inicializado), y `batch/mlruns/` contiene dos carpetas de ejecución con artefactos `model_ecg`. Son evidencia de ejecuciones anteriores, no de una ejecución en esta sesión.

**Pendientes**

- **PENDIENTE:** levantar Docker Desktop y confirmar que los seis servicios quedan sanos y que Kafka crea los tópicos sin carrera (`init-kafka` usa `sleep 10`).
- **PENDIENTE:** confirmar la versión real de PostgreSQL dentro del contenedor (`postgres:15` en el compose) y que `data/postgres` fue creado por esa versión.
- **PENDIENTE:** confirmar la configuración del datasource de Grafana en un entorno limpio.

### 2.3 Vista dinámica · recorrido de un escenario existente

**Escenario:** una muestra de ECG del registro MIT-BIH `100` entra por el simulador y termina en una consulta `GET /unified/PACIENTE-100`, pasando por la Speed Layer y por la Batch Layer.

**Resultado esperado:** la muestra se publica en Kafka, se archiva en el Data Lake, se evalúa contra el modelo y, tras la ejecución batch, aparece agregada en la vista histórica. La API fusiona la tendencia batch con las alertas del día.

**Trayecto rápido (Speed Layer) y archivo inmutable (Data Lake):**

```mermaid
sequenceDiagram
  autonumber
  participant S as Sensor simulado
  participant K as Kafka ecg_raw
  participant L as Ingesta Data Lake
  participant F as Data Lake JSONL
  participant D as Detector Speed
  participant M as MLflow
  participant P as PostgreSQL

  Note over S: wfdb.rdrecord data/raw/100
  D->>M: load_model models:/model_ecg/... (al iniciar)
  loop cada muestra (~10 ms)
    S->>K: send(patient_id, ecg_value, timestamp)
  end
  par Consumidores independientes
    K-->>L: consume earliest, grupo datalake-group
    L->>F: append de una línea JSON
  and
    K-->>D: consume latest
    D->>D: buffer de 100 por paciente
    D->>P: INSERT cardiac_anomalies (ventana llena)
  end
```

**Trayecto batch y consulta unificada:**

```mermaid
sequenceDiagram
  autonumber
  participant SCH as Scheduler
  participant BP as Batch processor
  participant F as Data Lake JSONL
  participant P as PostgreSQL
  participant C as Cliente HTTP
  participant A as Query API
  participant G as Grafana

  loop cada 60 s
    SCH->>BP: subprocess [sys.executable, batch_daily_processor.py]
    BP->>F: lee raw_ecg.jsonl del día
    BP->>BP: groupby patient_id: count, mean, max, min
    BP->>P: UPSERT vitals_daily_batch
  end
  C->>A: GET /unified/PACIENTE-100
  A->>P: SELECT batch de los últimos 7 días
  A->>P: SELECT alertas de hoy
  A-->>C: JSON clinical_view
  G->>P: SQL de los paneles
```

**Evidencia y resultado observado**

- `data/datalake/2026-11-05/raw_ecg.jsonl` contiene **79 912 líneas**, todas del paciente `PACIENTE-100`. La primera es `2026-11-05T21:21:45.964733` y la última `2026-11-05T21:36:17.881455` (≈14 min 32 s; ≈91.6 muestras/s efectivas, coherente con `time.sleep(0.01)` más el costo de envío). Esto confirma que el trayecto sensor → Kafka → Data Lake produjo datos reales en una ejecución anterior.
- Cada línea tiene exactamente las claves `patient_id`, `ecg_value` y `timestamp`, como arma `sensor_simulador.py:59-63`.
- `batch/mlruns/` contiene dos ejecuciones con artefactos `model_ecg`, lo que confirma que el entrenamiento y el registro en MLflow se ejecutaron al menos una vez.
- **No se re-ejecutó el pipeline en esta sesión** porque Docker Desktop estaba detenido; el resultado anterior es la evidencia observada, no una medición de hoy.

**Observaciones y pendientes**

- El detector usa `latest`: si se inicia después del sensor, no analiza los mensajes ya publicados. El Data Lake usa `earliest` y un grupo estable, por lo que sí recupera lo pendiente. **PENDIENTE:** documentar el orden de arranque recomendado para la demo.
- El scheduler ejecuta el batch cada 60 s con la fecha del día en curso. Cerca de la medianoche, el último tramo del día anterior podría quedar sin agregar hasta ejecutar el procesador con una fecha explícita. **PENDIENTE:** verificarlo con una fecha controlada.
- El filtro `DATE(timestamp) = today` de `/unified` usa marcas de tiempo sin zona horaria. **PENDIENTE:** comprobar el efecto de la zona horaria del contenedor frente a la hora local de Windows.

---

## 3. Problema u oportunidad

**Necesidad concreta:** que el panel de control y la configuración de arranque apunten al PostgreSQL **del proyecto** (puerto de anfitrión 5433) y no al 5432, donde hoy escucha un PostgreSQL local ajeno.

**Evidencia observada**

| # | Observación | Fuente |
|---|---|---|
| 1 | El compose publica PostgreSQL en `5433:5432` | `docker-compose.yml:36-37` |
| 2 | La configuración local usa `DB_PORT=5433` | `.env` (ignorado), línea de `DB_PORT` |
| 3 | El launcher comprueba y etiqueta **5432** | `main_launcher.py:31` y `:79`: `check_port("localhost", 5432)` |
| 4 | La plantilla de entorno sigue en **5432** | `.env.example:7`: `DB_PORT=5432` |
| 5 | El README indica `localhost:5432` para Grafana | `README.md:154` |
| 6 | En el anfitrión, 5432 está ocupado por un PostgreSQL 18 ajeno; 5433 está cerrado porque Docker está apagado | `Get-NetTCPConnection -State Listen -LocalPort 5432` → PID 6264, `postgres.exe`; `psycopg2` con `admin/admin` → autenticación fallida en 5432 y conexión rechazada en 5433 |
| 7 | El chequeo de socket del launcher da **5432 abierto** y **5433 cerrado** | `socket.create_connection` con 0.3 s de espera |

**Consecuencia concreta:** con Docker apagado y el PostgreSQL 18 local encendido, el launcher pinta el LED de PostgreSQL en **verde** aunque la base del proyecto no exista. No es solo un número equivocado: es un **falso positivo** que puede llevar a diagnosticar mal el pipeline. En el sentido inverso, si el PostgreSQL local se apaga y Docker sigue apagado, el LED queda rojo sin explicar que el 5433 es el puerto correcto.

Además, un estudiante que siga el README y ejecute `cp .env.example .env` obtiene `DB_PORT=5432` y se conecta al servidor equivocado (o falla la autenticación), aunque el compose esté bien.

**A quién o qué beneficia:** a quien opera la demo desde `main_launcher.py`, a quien prepara el entorno por primera vez y a la claridad del diagnóstico de fallos. Beneficia el atributo de calidad **observabilidad** y la **reproducibilidad** del arranque.

**Por qué importa para este proyecto:** la arquitectura Lambda separa responsabilidades, pero el panel de control es el punto de entrada de la demostración; si su semáforo miente, la primera conclusión del estudiante sobre el estado del sistema es incorrecta.

**Tipo:** configuración / observabilidad (con una corrección de documentación ejecutable).

---

## 4. Propuesta de mejora pequeña

**Nombre:** *Alinear el puerto de PostgreSQL y hacer que el launcher lo lea de `.env`.*

**Qué sí se cambiará**

1. **`main_launcher.py`:** cargar `.env` desde la carpeta del propio launcher (mismo patrón que `clean_project.py:34-35`), leer `DB_PORT` con valor de respaldo `5432`, validarlo como entero y usarlo tanto en la etiqueta `Postgres (5433)` como en `check_port("localhost", <puerto>)`.
2. **`.env.example`:** cambiar `DB_PORT=5432` por `DB_PORT=5433`, para que la plantilla coincida con el mapeo del compose y con el `.env` real.
3. **`README.md:154`:** corregir la indicación de Grafana: `postgres:5432` es correcto para Grafana dentro de Docker; para un cliente en el anfitrión debe decir `localhost:5433`, no `localhost:5432`.

**Qué queda fuera**

- No se toca el mapeo `5433:5432` de `docker-compose.yml`: es un cambio previo que se conserva.
- No se cambian los valores actuales de `.env` ni las credenciales.
- No se modifica el esquema de PostgreSQL, las tablas, la API, el sensor, el detector ni el batch.
- No se añaden healthchecks de Docker ni se cambia el `sleep 10` de `init-kafka`.
- No se sustituye el chequeo TCP por una consulta SQL. Se deja como mejora posterior (ver 5).
- No se corrige el resto del README ni se agrega aprovisionamiento de Grafana.

**Archivos o componentes que podrían cambiar**

| Archivo | Cambio previsto | Tamaño aproximado |
|---|---|---|
| `main_launcher.py` | Importar `dotenv`, resolver `.env`, calcular `self.pg_port`, usarlo en el estado y en el chequeo | ~10-15 líneas |
| `.env.example` | `DB_PORT=5433` | 1 línea |
| `README.md` | Aclarar `localhost:5433` para el anfitrión | 1 línea |

**Interfaces, formatos o responsabilidades que se deben conservar**

- Los nombres y rutas de los seis módulos del launcher (`batch/train_model.py`, etc.) y la forma de lanzarlos (`sys.executable`, `-u`) no cambian.
- `check_port(host, port)` conserva su semántica: conexión TCP con 0.3 s de espera; no se convierte en una consulta a la base.
- Las etiquetas de estado siguen siendo legibles para el usuario; solo cambia el número de PostgreSQL.
- El valor de respaldo sigue siendo `5432` si no hay `.env` o si `DB_PORT` no es válido.
- No se agregan dependencias: `python-dotenv` ya está en `requirements.txt` y se verificó su importación en el `venv`; `tkinter` 8.6 también está disponible. `psycopg2` no se necesita para este cambio.

**Efecto previsto en la vista estática:** no aparece ni desaparece ningún componente. El launcher pasa a depender de la configuración `.env` (dependencia que ya existe en el resto del sistema) y mantiene su relación de solo observación con PostgreSQL. La tabla de elementos no cambia.

**Efecto previsto en la vista física:** el chequeo y la etiqueta pasan de `5432` a `5433`, que es el puerto realmente publicado por el contenedor. No se agrega ningún nodo ni contenedor; cambia el puerto observado por el proceso del anfitrión.

**Efecto previsto en la vista dinámica:** solo cambia el bucle de monitoreo del launcher (`monitor_infrastructure`). El recorrido de la muestra, la ingesta, la inferencia, el batch y la consulta no se modifican.

**Riesgo principal y cómo reducirlo**

- **Riesgo:** que `DB_PORT` falte o no sea numérico y el launcher falle al arrancar. **Mitigación:** función de lectura con `try/except`, valor de respaldo `5432` y un mensaje claro; se prueba con `.env` ausente y con `DB_PORT=abc`.
- **Riesgo:** que `.env` no se encuentre si el launcher se ejecuta desde otra carpeta. **Mitigación:** resolver la ruta desde `os.path.dirname(os.path.abspath(__file__))`, como ya hace `clean_project.py`. Aun así, los scripts del pipeline se resuelven relativos al directorio actual; el README indica ejecutar desde la raíz. Se documenta el límite.
- **Riesgo:** que el equipo prefiera 5432 y el cambio oculte esa decisión. **Mitigación:** el valor se lee de `.env`; si el equipo cambia de puerto, el launcher lo sigue sin tocar código.

### Criterios de aceptación y comprobación

| Criterio observable | Cómo se comprobará | Entorno requerido | Resultado esperado |
|---|---|---|---|
| 1. El launcher usa el puerto configurado y lo muestra | Inspeccionar `main_launcher.py`; abrir el launcher con el `.env` actual | Windows + venv | Etiqueta `Postgres (5433)`; el chequeo usa el puerto leído y el único `5432` que queda es el valor de respaldo documentado |
| 2. Sin Docker, con el `.env` actual y el PostgreSQL 18 local en 5432, el LED es rojo | Detener Docker; confirmar que 5432 sigue abierto y 5433 cerrado; abrir el launcher | Windows, sin Docker | LED rojo; se elimina el falso positivo actual |
| 3. Con el PostgreSQL del proyecto arriba, el LED es verde en ≤5 s | `docker compose up -d postgres`; esperar; `Test-NetConnection localhost -Port 5433`; abrir el launcher | Docker Desktop | LED verde y puerto 5433 accesible |
| 4. Al detener PostgreSQL, el LED vuelve a rojo en ≤5 s | `docker compose stop postgres`; observar el launcher | Docker Desktop | LED rojo |
| 5. Un entorno nuevo no requiere editar el puerto a mano | En una copia temporal del proyecto, copiar `.env.example` a `.env`; levantar postgres; abrir el launcher | Windows + Docker | `DB_PORT=5433` y LED verde sin ediciones manuales |
| 6. Sin `.env` o con `DB_PORT` inválido, el launcher no falla | Ejecutar con `.env` ausente y con `DB_PORT=abc` en una copia temporal | Windows | Arranca, usa 5432 como respaldo y no muestra traceback |
| 7. El arranque y la detención de módulos no cambian | Pulsar INICIAR/DETENER en un módulo (por ejemplo, la API) y revisar la consola | Windows + venv | Se lanza `sys.executable -u <script>` y se detiene igual que antes |

**Pruebas previstas (semana 2, todavía no ejecutadas)**

```powershell
# 1. Verificar que no quedan puertos fijos en el launcher
Select-String -Path main_launcher.py -Pattern "Postgres|DB_PORT|5432|5433"

# 2. Caso sin Docker: el PostgreSQL 18 local sigue en 5432 y el proyecto en 5433
Get-NetTCPConnection -State Listen -LocalPort 5432
.\venv\Scripts\python.exe main_launcher.py

# 3. Caso con Docker
docker compose up -d postgres
Test-NetConnection localhost -Port 5433
.\venv\Scripts\python.exe main_launcher.py
docker compose stop postgres
```

> **Nota:** estas pruebas corresponden a la implementación de la semana 2. En esta entrega solo se documenta el problema y el criterio; no se modificó el código.

---

## 5. Decisión y pendientes

**Propuesta que se acuerda implementar:** alinear el puerto de PostgreSQL en `.env.example` y `README.md`, y hacer que `main_launcher.py` lea `DB_PORT` de `.env` para su etiqueta y su chequeo de estado.

**Motivo de la elección frente a alternativas**

| Alternativa | Evaluación |
|---|---|
| Revertir el compose a `5432:5432` | **Descartada.** Vuelve a chocar con el PostgreSQL 18 local que ocupa 5432 y deshace un cambio previo que se debe conservar. |
| Cambiar solo el launcher a `5433` fijo | **Descartada.** Arregla el síntoma de hoy, pero repite el problema si el puerto cambia; no alinea `.env.example` ni el README. |
| Parametrizar el compose con `${DB_PORT}:5432` | **Pospuesta.** Es más robusta a futuro, pero toca el mapeo que se decidió conservar y amplía el alcance; se puede evaluar después de estabilizar la mejora. |
| Sustituir el chequeo TCP por `SELECT 1` con `psycopg2` | **Pospuesta.** Distinguiría “puerto abierto” de “base lista”, pero agrega conexiones y complejidad; el problema inmediato es el puerto equivocado. Se registra como siguiente paso. |

**Pregunta que se resolverá antes de editar código:** ¿el equipo confirma que 5433 es el puerto estándar para el PostgreSQL del proyecto y que el PostgreSQL 18 local seguirá ocupando 5432 en los equipos de la práctica? Si la respuesta es que no, la mejora debe incluir la parametrización del compose.

**Siguiente acción concreta para la semana 2:** crear una rama de trabajo, implementar los tres cambios, ejecutar los criterios 1, 2 y 6 sin Docker y los criterios 3, 4 y 5 con Docker Desktop; registrar comando, salida y entorno.

**Estimación personal de tiempo disponible:** 2–4 horas (una sesión de implementación y una de pruebas).

---

## 6. Revisión de este avance

- [x] Se confirmaron rama, commit y cambios que no se deben sobrescribir.
- [x] Las vistas describen el sistema actual y tienen evidencia en archivos, o marcan claramente lo pendiente.
- [x] El problema está sustentado con código, configuración y una observación del entorno; no es solo una idea del agente.
- [x] La propuesta cabe en el tiempo disponible y tiene exclusiones explícitas.
- [x] Están definidos los criterios y comandos de comprobación.
- [x] Están identificadas las responsabilidades, interfaces y flujos que deben preservarse.

> **Nota de revisión:** las marcas anteriores resumen la evidencia recogida por el agente. El estudiante debe confirmar el nombre, el grupo, la decisión de 5433 y la ejecución real de las pruebas antes de entregar.
