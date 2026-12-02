# API de la Tienda con SQLite

Proyecto actualizado hasta la Guía 5 de FastAPI. Implementa CRUD de productos y categorías, autenticación JWT, roles y persistencia real con SQLite.

## Instalar

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Ejecutar

```powershell
python -m uvicorn main:app --reload
```

Abra `http://127.0.0.1:8000/docs`.

## Organización

- `main.py`: crea la aplicación y conecta los routers.
- `database.py`: conexión SQLite, creación de tablas y datos iniciales.
- `seguridad.py`: hashing de contraseñas, creación y validación de JWT, y control de roles.
- `routers/auth.py`: login, registro de usuarios y consulta del usuario autenticado.
- `routers/productos.py`: modelo, datos y CRUD de productos.
- `routers/categorias.py`: modelo, datos y CRUD de categorías.
- `test_main.py`: pruebas automáticas.
- `taller_sql.py`: práctica de SQL solicitada en la actividad 3.2.

## Seguridad

Los endpoints `GET` son públicos. Para crear o actualizar se necesita un token; para eliminar se necesita el rol `admin`.

Usuarios iniciales:

- `admin@tienda.com` / `admin123`: administrador; puede crear, actualizar y eliminar.
- `ana@tienda.com` / `ana123`: cliente; puede crear y actualizar, pero no eliminar.
- También están disponibles `admin` / `admin123` y `ana` / `ana123` para las pruebas de las guías anteriores.

En Swagger (`/docs`), use `POST /auth/login` con los datos de uno de los usuarios. Copie el valor de `access_token`, pulse **Authorize** y pegue solo el token. Después pruebe los endpoints protegidos.

También puede registrar un cliente desde `POST /auth/registro` y luego iniciar sesión con él.

## Persistencia con SQLite Guía 5

Al iniciar la aplicación se crea automáticamente `tienda.db`. Allí se guardan las tablas `usuarios`, `categorias` y `productos`; por eso los datos siguen existiendo después de detener y volver a ejecutar la API.

No subas `tienda.db` al repositorio: ya está incluido en `.gitignore`.

Los productos se crean y actualizan con `categoria_id`. Consulta primero `GET /categorias` para conocer los ID disponibles.

Para realizar el taller de SQL de la guía ejecuta:

```powershell
python taller_sql.py
```

El script genera `taller.db`, realiza INSERT, SELECT, UPDATE y DELETE, y compara una consulta insegura con una parametrizada.

## Endpoints

### Productos

- `GET /productos`
- `GET /productos/buscar?nombre=monitor`
- `GET /productos/{producto_id}`
- `POST /productos`
- `PUT /productos/{producto_id}`
- `DELETE /productos/{producto_id}`

### Categorías

- `GET /categorias`
- `GET /categorias/{categoria_id}`
- `POST /categorias`
- `PUT /categorias/{categoria_id}`
- `DELETE /categorias/{categoria_id}`
- `GET /categorias/{categoria_id}/productos`

### Autenticación

- `POST /auth/login`
- `POST /auth/registro`
- `GET /auth/yo`

## Respuestas importantes

- `200`: consulta, actualización o eliminación correcta.
- `201`: recurso creado correctamente.
- `404`: el ID solicitado no existe.
- `422`: los datos enviados están incompletos o son inválidos.
- `401`: falta el token, el token venció o no es válido.
- `403`: el usuario inició sesión, pero no tiene permiso para eliminar.
- `400`: la categoría no existe, el nombre está repetido o se intenta borrar una categoría con productos.

## Ejecutar pruebas

```powershell
python -m pytest -q
```
