# Evidencias de pruebas · mejora del puerto de PostgreSQL en el launcher

**Fecha:** 2026-12-04  
**Entorno:** Windows 11 Pro 10.0.26300 (AMD64); `venv` con Python 3.12.6; Docker 29.8.2; Docker Compose 5.6.0; PostgreSQL 18 local en `5432` (ajeno al proyecto); repositorio en `C:\Users\R1057\Desktop\arqui\lambda-architecture`.

---

## 1. Pruebas unitarias

Comando, desde la raíz del repositorio:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -t . -v
```

Salida observada:

```text
test_detecta_puerto_abierto (tests.test_launcher_db_port.TestCheckPort.test_detecta_puerto_abierto) ... ok
test_detecta_puerto_cerrado (tests.test_launcher_db_port.TestCheckPort.test_detecta_puerto_cerrado) ... ok
test_lee_puerto_configurado (tests.test_launcher_db_port.TestPuertoPostgres.test_lee_puerto_configurado) ... ok
test_rechaza_puerto_fuera_de_rango (tests.test_launcher_db_port.TestPuertoPostgres.test_rechaza_puerto_fuera_de_rango) ... ok
test_usa_respaldo_si_falta (tests.test_launcher_db_port.TestPuertoPostgres.test_usa_respaldo_si_falta) ... ok
[WARN] DB_PORT inválido ('70000'); se usará el valor de respaldo 5432.
[WARN] DB_PORT inválido ('abc'); se usará el valor de respaldo 5432.
test_usa_respaldo_si_no_es_numero (tests.test_launcher_db_port.TestPuertoPostgres.test_usa_respaldo_si_no_es_numero) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.318s

OK
```

**Alcance:** valida el parseo de `DB_PORT` (5433, ausente, `abc`, 70000) y el chequeo TCP con un socket abierto y otro cerrado. **No** demuestra que PostgreSQL esté disponible; para eso está la prueba de integración.

---

## 2. Puerto configurado y chequeo TCP

Comando:

```powershell
.\venv\Scripts\python.exe -c "from main_launcher import _leer_puerto_postgres, LambdaCommandCenter; print('DB_PORT leido:', _leer_puerto_postgres()); print('check 5432:', LambdaCommandCenter.check_port('localhost', 5432)); print('check 5433:', LambdaCommandCenter.check_port('localhost', 5433))"
```

Salida observada (con Docker apagado y el PostgreSQL 18 local encendido):

```text
DB_PORT leido: 5433
check 5432: True
check 5433: False
```

**Lectura:** el launcher ya no toma el `5432` local como si fuera el PostgreSQL del proyecto. El `True` de 5432 es precisamente el falso positivo que existía antes.

---

## 3. Etiqueta real del launcher

Se instanciaron `Tk` y `LambdaCommandCenter` y se leyó `infra_status`:

```text
pg_port: 5433
etiqueta: ['Postgres (5433)']
```

---

## 4. Prueba A/B del LED sin Docker

Se ejecutó un script temporal que crea el launcher dos veces: primero sin listener en `5433` y después con un socket escuchando en `5433`.

```text
SIN listener en 5433: status=False fill=#ef4444 etiqueta=Postgres (5433)
CON listener en 5433: status=True fill=#10b981 etiqueta=Postgres (5433)
```

**Lectura:** `#ef4444` es el rojo de `danger` y `#10b981` el verde de `success` en `main_launcher.py`. El script imprimió avisos benignos de Tk al destruir las ventanas de prueba; no afectan el resultado.

---

## 5. Prueba de integración con Docker

### 5.1 Arranque del PostgreSQL del proyecto

```powershell
docker compose up -d postgres
docker compose ps
```

Salida relevante:

```text
Container lambda-architecture-postgres-1 Started
NAME                             IMAGE         STATUS          PORTS
lambda-architecture-postgres-1   postgres:15   Up              0.0.0.0:5433->5432/tcp, [::]:5433->5432/tcp
```

`docker compose` avisó que `version` es obsoleto; es un aviso preexistente del archivo y no impide el arranque.

### 5.2 Consulta a la base del proyecto

```text
intento 1: ... FATAL: the database system is starting up
intento 2: ... FATAL: the database system is starting up
DB=medical_iot user=admin server=PostgreSQL 15.19 (Debian 15.19-1.pgdg13+2) on x86_64-pc-linux-gnu
cardiac_anomalies=263174 vitals_daily_batch=1
launcher: status=True fill=#10b981 etiqueta=Postgres (5433)
```

**Lectura:** el puerto `5433` corresponde al PostgreSQL 15.19 del proyecto, base `medical_iot`; el launcher lo detecta en verde. Los dos primeros intentos fallaron porque el contenedor todavía estaba iniciando, no por la mejora.

### 5.3 Detención y vuelta a rojo

```powershell
docker compose stop postgres
docker compose ps
```

Salida relevante:

```text
Container lambda-architecture-postgres-1 Stopped
NAME      IMAGE     COMMAND   SERVICE   CREATED   STATUS    PORTS
5433 CLOSED
```

Después de detenerlo:

```text
DB_PORT: 5433
check 5432: True
check 5433: False
launcher: status=False fill=#ef4444 etiqueta=Postgres (5433)
```

**Lectura:** el LED vuelve a rojo y `5432` sigue abierto por el PostgreSQL local; el launcher ya no lo confunde con la base del proyecto.

---

## 6. Validaciones estáticas

```powershell
.\venv\Scripts\python.exe -m py_compile main_launcher.py tests\test_launcher_db_port.py
git diff --check
```

Resultado: `py_compile` con código 0 y `git diff --check` sin errores (código 0). Se normalizó el salto de línea final de `docker-compose.yml` para que la comprobación quedara limpia.

---

## 7. Límites de estas pruebas

- El chequeo del launcher es TCP: no autentica ni consulta la base. Si otro proceso ocupara `5433`, el LED podría dar un falso positivo.
- Solo se probó en Windows 11; no se probó macOS ni Linux.
- No se re-ejecutó el pipeline completo de ECG (sensor → Kafka → Data Lake → detector → batch → API); la prueba se centró en la ruta modificada del launcher y en la disponibilidad del PostgreSQL del proyecto.
- El contenedor `postgres` quedó detenido al cierre; Docker Desktop quedó en ejecución.
