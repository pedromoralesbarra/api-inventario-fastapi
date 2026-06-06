from contextlib import asynccontextmanager
from sqlite3 import Connection

from fastapi import Depends, FastAPI, HTTPException, Query, status

from app.database import get_db, init_db
from app.repository import (
    DuplicateProductError,
    InvalidStockOperationError,
    ProductNotFoundError,
    category_summary,
    create_product,
    delete_product,
    get_product,
    inventory_summary,
    list_products,
    update_product,
    update_stock,
)
from app.schemas import (
    CategorySummary,
    InventorySummary,
    ProductCreate,
    ProductOut,
    ProductUpdate,
    StockUpdate,
)
from app.security import require_api_key


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="API de inventario",
    description="API REST para gestionar productos, stock y reportes de inventario.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {
        "message": "API de inventario funcionando",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/products",
    response_model=list[ProductOut],
    tags=["products"],
    dependencies=[Depends(require_api_key)],
)
def read_products(
    search: str | None = Query(default=None, min_length=2),
    category: str | None = Query(default=None, min_length=2),
    low_stock: bool = False,
    db: Connection = Depends(get_db),
) -> list[dict[str, object]]:
    return list_products(db, search=search, category=category, low_stock=low_stock)


@app.post(
    "/products",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    tags=["products"],
    dependencies=[Depends(require_api_key)],
)
def add_product(
    product: ProductCreate, db: Connection = Depends(get_db)
) -> dict[str, object]:
    try:
        return create_product(db, product)
    except DuplicateProductError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un producto con ese nombre.",
        ) from error


@app.get(
    "/products/{product_id}",
    response_model=ProductOut,
    tags=["products"],
    dependencies=[Depends(require_api_key)],
)
def read_product(product_id: int, db: Connection = Depends(get_db)) -> dict[str, object]:
    try:
        return get_product(db, product_id)
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        ) from error


@app.patch(
    "/products/{product_id}",
    response_model=ProductOut,
    tags=["products"],
    dependencies=[Depends(require_api_key)],
)
def edit_product(
    product_id: int, changes: ProductUpdate, db: Connection = Depends(get_db)
) -> dict[str, object]:
    try:
        return update_product(db, product_id, changes)
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        ) from error
    except DuplicateProductError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un producto con ese nombre.",
        ) from error


@app.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["products"],
    dependencies=[Depends(require_api_key)],
)
def remove_product(product_id: int, db: Connection = Depends(get_db)) -> None:
    try:
        delete_product(db, product_id)
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        ) from error


@app.post(
    "/products/{product_id}/stock",
    response_model=ProductOut,
    tags=["stock"],
    dependencies=[Depends(require_api_key)],
)
def change_stock(
    product_id: int, stock_update: StockUpdate, db: Connection = Depends(get_db)
) -> dict[str, object]:
    try:
        return update_stock(db, product_id, stock_update)
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        ) from error
    except InvalidStockOperationError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes dejar el stock bajo cero.",
        ) from error


@app.get(
    "/reports/summary",
    response_model=InventorySummary,
    tags=["reports"],
    dependencies=[Depends(require_api_key)],
)
def read_inventory_summary(db: Connection = Depends(get_db)) -> dict[str, object]:
    return inventory_summary(db)


@app.get(
    "/reports/categories",
    response_model=list[CategorySummary],
    tags=["reports"],
    dependencies=[Depends(require_api_key)],
)
def read_category_summary(db: Connection = Depends(get_db)) -> list[dict[str, object]]:
    return category_summary(db)
