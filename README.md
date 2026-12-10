# Proyecto 3: Sistema de Venta de Golosinas (QSA)

Aplicación web desarrollada con **Python 3.14.4**, **Flask** (bajo **Arquitectura Limpia**) y **PostgreSQL** para el curso **Ingeniería de Software 3 – Control de Calidad (QSA)** (UMSA).

- **Autor:** Yujra Machaca Gabriel
- **Requerimientos implementados:** `RF-01` a `RF-05`, `RNF-01` (500 productos), `RNF-02` (< 2 segundos), `RNF-03` (integridad ACID).
- **Módulos McCabe aislados:** `MOD-01` (`calcular_total_venta`, $V(G)=7$) y `MOD-02` (`validar_y_descontar_stock`, $V(G)=6$).

---

## 1. Requisitos del Entorno (Windows)

| Componente | Versión requerida / recomendada | Notas |
| :--- | :--- | :--- |
| **Sistema Operativo** | Windows 10 / Windows 11 | Probado en PowerShell y CMD |
| **Python** | **3.14.4** (compatible con 3.11+) | Marcar *"Add python.exe to PATH"* al instalar |
| **PostgreSQL** | **16.x (estable)** (compatible con 14, 15, 16 y 17) | Se puede cambiar host/puerto/clave en `.env` |
| **Navegador Web** | Chrome, Edge o Firefox | Interfaz **100% offline** (no requiere internet para estilos) |

---

## 2. Arquitectura Limpia del Proyecto

```text
proyecto3_ventas_golosinas/
├── run.py                                      # Punto de entrada Flask (http://127.0.0.1:5000/)
├── requirements.txt                            # Dependencias compatibles con Python 3.14.4
├── .env.example                                # Plantilla de variables de entorno
├── sql/
│   ├── 01_schema.sql                           # Tablas, restricciones CHECK/UNIQUE/FK e índices
│   └── 02_seed_500_productos.sql               # Carga semilla de 500 golosinas en Bs. (RNF-01)
├── scripts/
│   └── init_db.py                              # Inicializa tablas y 500 productos desde Python
├── src/
│   ├── domain/                                 # CAPA DE DOMINIO (reglas puras, sin Flask ni SQL)
│   │   ├── entities/                           # Producto, Venta, DetalleVenta
│   │   ├── repositories/                       # Interfaces IProductoRepository, IVentaRepository
│   │   └── services/                           # logica_mccabe.py (MOD-01 y MOD-02), servicios
│   ├── application/                            # CAPA DE APLICACIÓN (Casos de Uso)
│   │   └── use_cases/                          # ProductoUseCase (CU-01/02), VentaUseCase (CU-03/04/05)
│   ├── infrastructure/                         # CAPA DE INFRAESTRUCTURA (PostgreSQL ACID)
│   │   └── database/                           # connection.py, PostgresProductoRepository, PostgresVentaRepository
│   └── presentation/                           # CAPA DE PRESENTACIÓN (Flask Web + API REST)
│       ├── app.py                              # Factory Flask + Middleware X-Response-Time-Ms
│       ├── routes/                             # web_routes.py, api_routes.py
│       ├── templates/                          # index.html
│       └── static/                             # css/styles.css, js/app.js
└── tests/
    └── test_mccabe_caja_blanca.py              # Pruebas unitarias pytest + auditoría AST (McCabe)
```

---

## 3. Instalación y Puesta en Marcha en Windows (Paso a Paso)

### Paso 1: Crear la base de datos en PostgreSQL

Elige **una** de estas dos opciones:

**Opción A – Desde pgAdmin 4 (más visual):**
1. Abre **pgAdmin 4** y conéctate a tu servidor local de PostgreSQL.
2. Clic derecho en **Databases → Create → Database...**
3. En *Database* escribe: `golosinas_db` y haz clic en **Save**.

**Opción B – Desde consola (CMD o PowerShell):**
```powershell
psql -U postgres -c "CREATE DATABASE golosinas_db;"
```

---

### Paso 2: Crear el entorno virtual e instalar dependencias (PowerShell)

Abre PowerShell dentro de la carpeta `proyecto3_ventas_golosinas` y ejecuta:

```powershell
# 1. Verificar versión de Python
python --version

# 2. Crear entorno virtual
python -m venv .venv

# 3. Activar entorno virtual en PowerShell
.\.venv\Scripts\Activate.ps1
```

> **Si PowerShell bloquea `Activate.ps1`**, ejecuta primero una sola vez:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```
> O usa **CMD** con: `.venv\Scriptsctivate.bat`

Luego instala las librerías:
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

---

### Paso 3: Configurar credenciales de PostgreSQL (`.env`)

Copia el archivo `.env.example` y renómbralo a `.env`:

```powershell
Copy-Item .env.example .env
```

Abre `.env` con el Bloc de notas o VS Code y coloca la contraseña y puerto del PostgreSQL instalado en el equipo:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=golosinas_db
DB_USER=postgres
DB_PASSWORD=tu_clave_de_postgres
```

---

### Paso 4: Crear tablas y cargar los 500 productos de golosinas (RNF-01)

Ejecuta el script automático (no requiere tener `psql` en el PATH):

```powershell
python scripts/init_db.py
```

Deberías ver:
```text
[OK] Ejecutado: 01_schema.sql
[OK] Ejecutado: 02_seed_500_productos.sql
[LISTO] Base de datos inicializada. Productos registrados: 500
```

*(Alternativamente, puedes abrir `sql/01_schema.sql` y luego `sql/02_seed_500_productos.sql` en el Query Tool de pgAdmin 4 y ejecutarlos con F5).*

---

### Paso 5: Ejecutar la aplicación web Flask

```powershell
python run.py
```

Abre tu navegador en: **http://127.0.0.1:5000/**

---

## 4. Comandos para Pruebas de Caja Blanca (McCabe)

Con el entorno virtual `.venv` activo, ejecuta:

```powershell
# Ejecutar pruebas unitarias de caminos independientes + auditoría AST
pytest -v

# Verificar Complejidad Ciclomática de McCabe con Radon
radon cc src/domain/services/logica_mccabe.py -s
```

Salida esperada de `radon cc`:
- `calcular_total_venta - B (7)` → $D = 6$, $V(G) = 7$
- `validar_y_descontar_stock - A (6)` → $D = 5$, $V(G) = 6$

---

## 5. Solución Rápida de Problemas en Equipo Prestado

1. **Error `psycopg` al instalar sin compilador C:** `requirements.txt` ya usa `psycopg[binary]` (rueda precompilada para Windows + Python 3.14). Si por alguna razón fallara en otra PC, instala `pip install psycopg2-binary`: el archivo `connection.py` detecta automáticamente cualquiera de los dos drivers.
2. **Puerto 5000 ocupado:** Cambia `FLASK_PORT=5050` en `.env` y entra a `http://127.0.0.1:5050/`.
3. **PostgreSQL usa puerto 5433:** Cambia `DB_PORT=5433` en `.env`.
