# RutaSur Fleet & Service API

API RESTful para el centro de servicios automotrices **RutaSur Fleet & Service**, construida con **Django** y **Django REST Framework (DRF)** sobre **MySQL**.

Administra **Clientes**, **Categorías de Servicio**, **Vehículos** y **Órdenes de Trabajo**. Toda la comunicación es en **JSON** y responde con códigos HTTP semánticos (200, 201, 204, 400 y 404).

> Por indicación del docente, esta versión **no implementa autenticación con JWT**.

---

## 1. Requisitos

- Python 3.10 o superior
- MySQL 8 (administrado con **MySQL Workbench**)
- Postman o Thunder Client (VS Code) para probar la API

## 2. Instalación y puesta en marcha

### Paso 1: Crear la base de datos con los datos de prueba

1. Abrir **MySQL Workbench** y conectarse al servidor local.
2. Ir a **File > Open SQL Script...** y elegir el archivo `rutasur_db.sql` (con la conexión de `root`).
3. Ejecutarlo con el botón del rayo ⚡.
4. Refrescar el panel **Schemas**: aparece la base `rutasur_db` con todas sus tablas y datos.

El script crea la base, el usuario `admin_rutasur_db` y las 4 tablas de la app (`taller_cliente`, `taller_categoriaservicio`, `taller_vehiculo` y `taller_ordentrabajo`) con sus datos precargados. Está pensado para ejecutarse una sola vez: si se repite, falla porque el usuario y las tablas ya existen. Para empezar de cero, borrar antes la base y el usuario:

```sql
DROP DATABASE rutasur_db;
DROP USER 'admin_rutasur_db'@'localhost';
```

### Paso 2: Configurar las credenciales

El `.sql` también crea el usuario de MySQL `admin_rutasur_db` (contraseña `2026`) con todos los permisos sobre `rutasur_db`. Por eso hay que ejecutarlo conectado como `root`.

Copiar `.env.example` con el nombre `.env`. Ya trae ese usuario configurado:

```bash
# Windows
copy .env.example .env
# Linux / macOS
cp .env.example .env
```

```env
DB_USER=admin_rutasur_db
DB_PASSWORD=2026
```

### Paso 3: Instalar dependencias y ejecutar

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate --fake-initial
python manage.py runserver
```

`migrate --fake-initial` crea las tablas internas de Django (usuarios, sesiones, admin) y marca la migración de `taller` como aplicada, porque sus tablas ya vienen en el `.sql`.

La API queda disponible en `http://127.0.0.1:8000/api/`.

### Alternativa: crear la base desde cero con migraciones

Si se prefiere no importar el `.sql`:

```sql
-- En MySQL Workbench
CREATE DATABASE rutasur_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

```bash
python manage.py migrate
python manage.py loaddata datos_iniciales
```

---

## 3. Estructura del proyecto

```
rutaSurAPI/
├── manage.py
├── requirements.txt
├── .env.example                 # Plantilla de variables de entorno (sin credenciales reales)
├── rutasur_db.sql               # Respaldo de MySQL: las 4 tablas + datos de prueba
├── README.md
├── DESARROLLO_IA.md
├── pruebas/
│   └── RutaSur_API.postman_collection.json
├── rutaSurAPI/                  # Proyecto principal
│   ├── __init__.py              # Activa PyMySQL como conector de MySQL
│   ├── settings.py              # MySQL, DRF (solo JSON) y lectura del .env
│   └── urls.py                  # Incluye las rutas de la app bajo /api/
└── taller/                      # App de la evaluación
    ├── models.py                # Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
    ├── serializers.py           # Validaciones y campos legibles
    ├── views.py                 # Vistas basadas en clases (APIView)
    ├── urls.py                  # Rutas /clientes/, /categorias/, /vehiculos/, /ordenes/
    ├── admin.py
    ├── fixtures/datos_iniciales.json
    └── migrations/0001_initial.py
```

## 4. Modelo de datos

| Modelo | Campos | Relaciones |
|---|---|---|
| **Cliente** | `rut` (único), `nombre`, `correo` (único), `telefono` | — |
| **CategoriaServicio** | `nombre` (único), `descripcion`, `activa` (por defecto `true`) | — |
| **Vehiculo** | `patente` (única, máx. 10), `marca`, `modelo`, `anio`, `propietario` | `propietario` → Cliente (`CASCADE`, `related_name="vehiculos"`) |
| **OrdenTrabajo** | `folio` (único), `vehiculo`, `categoria`, `diagnostico`, `costo_total`, `estado`, `fecha_creacion` | `vehiculo` → Vehiculo (`PROTECT`), `categoria` → CategoriaServicio (`PROTECT`), ambos con `related_name="ordenes"` |

Estados de una orden: `INGRESADA`, `EN_REPARACION`, `FINALIZADA`.

## 5. Endpoints

Todos los recursos aceptan `GET`, `POST`, `PUT`, `PATCH` y `DELETE`.

| Recurso | Colección (GET, POST) | Detalle (GET, PUT, PATCH, DELETE) | Filtros |
|---|---|---|---|
| Clientes | `/api/clientes/` | `/api/clientes/<id>/` | — |
| Categorías | `/api/categorias/` | `/api/categorias/<id>/` | `?activa=true` / `?activa=false` |
| Vehículos | `/api/vehiculos/` | `/api/vehiculos/<id>/` | — |
| Órdenes | `/api/ordenes/` | `/api/ordenes/<id>/` | `?estado=INGRESADA` / `EN_REPARACION` / `FINALIZADA` |

### Códigos de respuesta

| Situación | Código |
|---|---|
| Listar u obtener un registro, actualizar con PUT o PATCH | `200 OK` |
| Crear un registro | `201 Created` |
| Eliminar un registro | `204 No Content` |
| Datos inválidos o regla de negocio no cumplida | `400 Bad Request` |
| Eliminar un registro que tiene órdenes asociadas (`PROTECT`) | `400 Bad Request` |
| El id no existe | `404 Not Found` |

### Ejemplos de payload JSON

**POST `/api/clientes/`**
```json
{
  "rut": "11.111.111-1",
  "nombre": "Cliente de Prueba",
  "correo": "prueba@rutasur.cl",
  "telefono": "+56911112222"
}
```
Respuesta `201` (el RUT queda normalizado como `11111111-1`).

**POST `/api/categorias/`**
```json
{
  "nombre": "Alineación y Balanceo",
  "descripcion": "Alineación computarizada y balanceo de ruedas.",
  "activa": true
}
```

**POST `/api/vehiculos/`**
```json
{
  "patente": "zx-cv-90",
  "marca": "Kia",
  "modelo": "Rio",
  "anio": 2020,
  "propietario": 1
}
```
Respuesta `201` (la patente queda como `ZXCV90` y se agrega el nombre del propietario):
```json
{
  "id": 5,
  "patente": "ZXCV90",
  "marca": "Kia",
  "modelo": "Rio",
  "anio": 2020,
  "propietario": 1,
  "propietario_nombre": "Valentina Araya Pizarro",
  "propietario_rut": "17602934-K"
}
```

**POST `/api/ordenes/`**
```json
{
  "folio": "RS-9001",
  "vehiculo": 1,
  "categoria": 2,
  "diagnostico": "Ruido en la suspensión delantera.",
  "costo_total": 55000,
  "estado": "INGRESADA"
}
```
Respuesta `201`:
```json
{
  "id": 7,
  "folio": "RS-9001",
  "vehiculo": 1,
  "vehiculo_patente": "KLRT45",
  "cliente_nombre": "Valentina Araya Pizarro",
  "categoria": 2,
  "categoria_nombre": "Suspensión y Dirección",
  "diagnostico": "Ruido en la suspensión delantera.",
  "costo_total": 55000.0,
  "estado": "INGRESADA",
  "fecha_creacion": "2026-12-17 20:13:19"
}
```

**PATCH `/api/ordenes/<id>/`** (cambiar solo el estado)
```json
{ "estado": "EN_REPARACION" }
```

## 6. Validaciones implementadas (`serializers.py`)

| Modelo | Regla | Tipo |
|---|---|---|
| Cliente | El RUT no puede tener espacios y debe tener guion y dígito verificador (`12345678-9`). Se normaliza quitando puntos y con la K en mayúscula. | `validate_rut` |
| Cliente | RUT y correo únicos (se comparan ya normalizados). | `validate_rut`, `validate_correo` |
| Vehículo | `anio` entre 1960 y 2027. | `validate_anio` |
| Vehículo | La patente se pasa a mayúsculas (sin espacios ni guiones) y debe tener al menos 6 caracteres alfanuméricos. | `validate_patente` |
| Orden | `costo_total` debe ser mayor a 0. | `validate_costo_total` |
| Orden | No se puede crear ni actualizar una orden con una categoría inactiva. | `validate` |
| Orden | Una orden `FINALIZADA` necesita un diagnóstico de al menos 15 caracteres. | `validate` |

Ejemplo de error `400`:
```json
{
  "categoria": ["La categoría \"Carga de Aire Acondicionado\" está inactiva y no puede usarse en una orden."]
}
```

## 7. Datos precargados

| Tabla | Cantidad | Detalle |
|---|---|---|
| Clientes | 3 | Valentina Araya Pizarro, Logística Austral Ltda. (cliente corporativo), Diego Navarrete Cárcamo |
| Categorías | 3 | Cambio de Aceite y Filtros y Suspensión y Dirección (activas), Carga de Aire Acondicionado (**inactiva**) |
| Vehículos | 4 | KLRT45 (Nissan Navara), BWXZ81 (Ford Ranger), JPDV27 (Suzuki Swift), RFHS93 (Volkswagen Crafter), de distintos clientes |
| Órdenes | 6 | Folios RS-1001 a RS-1006: 2 `INGRESADA`, 2 `EN_REPARACION`, 2 `FINALIZADA` |

## 8. Pruebas (Postman / Thunder Client)

El archivo `pruebas/RutaSur_API.postman_collection.json` contiene **53 peticiones** con verificaciones automáticas:

- CRUD exitoso (200, 201 y 204) en las 4 tablas.
- Un caso `400` por cada regla de validación.
- Consultas a IDs inexistentes (`404`).

**En Postman:** *Import* → elegir el archivo → abrir la colección → *Run collection*.

**En Thunder Client:** pestaña *Collections* → menú ☰ → *Import* → elegir el archivo.

La colección usa la variable `base_url` (`http://127.0.0.1:8000`). Conviene ejecutarla en orden sobre la base recién importada. Las pruebas crean sus propios registros y los borran al final, así que se puede ejecutar varias veces y los datos precargados quedan intactos.
