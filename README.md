# API de inventario con FastAPI

API REST para gestionar productos, stock y reportes de inventario. Este proyecto esta pensado para portafolio laboral: usa una arquitectura simple por capas, base de datos SQLite, validaciones, pruebas automatizadas y GitHub Actions.

## Funcionalidades

- Crear productos.
- Listar productos.
- Buscar productos por texto.
- Filtrar productos por categoria.
- Ver productos con bajo stock.
- Actualizar datos de producto.
- Sumar o descontar stock.
- Evitar stock negativo.
- Eliminar productos.
- Ver resumen general del inventario.
- Ver resumen por categoria.
- Documentacion interactiva con Swagger UI en `/docs`.

## Tecnologias

- Python 3.12
- FastAPI
- SQLite
- Pydantic
- Pytest
- GitHub Actions

## Estructura

```text
api-inventario-fastapi/
├── app/
│   ├── database.py
│   ├── main.py
│   ├── repository.py
│   └── schemas.py
├── tests/
│   └── test_api.py
├── .github/workflows/tests.yml
├── requirements.txt
├── requirements-dev.txt
├── iniciar.bat
└── README.md
```

## Instalacion

Crear entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```powershell
python -m pip install -r requirements-dev.txt
```

## Ejecutar API

```powershell
python -m uvicorn app.main:app --reload
```

Tambien puedes usar:

```powershell
python .\main.py
```

O abrir con doble clic:

```text
iniciar.bat
```

Luego abre:

```text
http://127.0.0.1:8000/docs
```

## Endpoints principales

```text
GET    /health
GET    /products
POST   /products
GET    /products/{product_id}
PATCH  /products/{product_id}
DELETE /products/{product_id}
POST   /products/{product_id}/stock
GET    /reports/summary
GET    /reports/categories
```

## Ejemplo de producto

```json
{
  "name": "Notebook Lenovo",
  "description": "Equipo para oficina",
  "category": "computacion",
  "price": 599990,
  "stock": 12
}
```

## Ejecutar pruebas

```powershell
python -m pytest
```

## Variables de entorno

La API usa SQLite. Por defecto guarda la base de datos en:

```text
data/inventory.db
```

Puedes cambiar la ruta con:

```powershell
$env:INVENTORY_DB_PATH="data/inventory.db"
```

Para proteger los endpoints de productos y reportes, define una API key:

```powershell
$env:INVENTORY_API_KEY="cambia-este-valor"
```

Luego envia la cabecera en cada solicitud protegida:

```text
X-API-Key: cambia-este-valor
```

Si `INVENTORY_API_KEY` no esta definida, la API funciona sin autenticacion para uso local.

## Seguridad

- Los datos locales en `data/`, `.env` y bases SQLite estan ignorados por Git.
- GitHub Actions ejecuta pruebas y auditoria de dependencias con `pip-audit`.
- Dependabot revisa dependencias Python y acciones de GitHub cada semana.
- No expongas esta API en internet sin definir `INVENTORY_API_KEY`.

## Habilidades que demuestra

- Desarrollo de APIs REST.
- Validacion de datos con Pydantic.
- Persistencia con SQLite.
- Separacion de responsabilidades.
- Manejo de errores HTTP.
- Pruebas automatizadas.
- Integracion continua con GitHub Actions.
- Documentacion tecnica para usuarios y reclutadores.

## Proximas mejoras

- Dockerfile.
- Migracion a PostgreSQL.
- Paginacion de productos.
- Dashboard web para visualizar inventario.
