import sqlite3

from app.schemas import ProductCreate, ProductUpdate, StockUpdate


class ProductNotFoundError(Exception):
    pass


class DuplicateProductError(Exception):
    pass


class InvalidStockOperationError(Exception):
    pass


def row_to_dict(row: sqlite3.Row | None) -> dict[str, object] | None:
    if row is None:
        return None

    return dict(row)


def list_products(
    connection: sqlite3.Connection,
    search: str | None = None,
    category: str | None = None,
    low_stock: bool = False,
) -> list[dict[str, object]]:
    query = "SELECT * FROM products WHERE 1 = 1"
    params: list[object] = []

    if search:
        query += " AND LOWER(name || ' ' || description) LIKE ?"
        params.append(f"%{search.lower()}%")

    if category:
        query += " AND LOWER(category) = ?"
        params.append(category.lower())

    if low_stock:
        query += " AND stock <= 5"

    query += " ORDER BY created_at DESC, id DESC"

    rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_product(connection: sqlite3.Connection, product_id: int) -> dict[str, object]:
    row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    product = row_to_dict(row)

    if product is None:
        raise ProductNotFoundError

    return product


def create_product(
    connection: sqlite3.Connection, product: ProductCreate
) -> dict[str, object]:
    try:
        cursor = connection.execute(
            """
            INSERT INTO products (name, description, category, price, stock)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                product.name,
                product.description,
                product.category.lower(),
                product.price,
                product.stock,
            ),
        )
        connection.commit()
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error).upper():
            raise DuplicateProductError from error
        raise

    return get_product(connection, int(cursor.lastrowid))


def update_product(
    connection: sqlite3.Connection, product_id: int, changes: ProductUpdate
) -> dict[str, object]:
    get_product(connection, product_id)
    fields = changes.model_dump(exclude_unset=True)

    if not fields:
        return get_product(connection, product_id)

    if "category" in fields and fields["category"] is not None:
        fields["category"] = str(fields["category"]).lower()

    assignments = [f"{field} = ?" for field in fields]
    values = list(fields.values())
    values.append(product_id)

    try:
        connection.execute(
            f"""
            UPDATE products
            SET {", ".join(assignments)}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            values,
        )
        connection.commit()
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error).upper():
            raise DuplicateProductError from error
        raise

    return get_product(connection, product_id)


def delete_product(connection: sqlite3.Connection, product_id: int) -> None:
    get_product(connection, product_id)
    connection.execute("DELETE FROM products WHERE id = ?", (product_id,))
    connection.commit()


def update_stock(
    connection: sqlite3.Connection, product_id: int, stock_update: StockUpdate
) -> dict[str, object]:
    product = get_product(connection, product_id)
    current_stock = int(product["stock"])

    if stock_update.operation == "add":
        new_stock = current_stock + stock_update.quantity
    else:
        new_stock = current_stock - stock_update.quantity

    if new_stock < 0:
        raise InvalidStockOperationError

    connection.execute(
        """
        UPDATE products
        SET stock = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (new_stock, product_id),
    )
    connection.commit()
    return get_product(connection, product_id)


def inventory_summary(connection: sqlite3.Connection) -> dict[str, object]:
    row = connection.execute(
        """
        SELECT
            COUNT(*) AS total_products,
            COALESCE(SUM(stock), 0) AS total_stock,
            COALESCE(SUM(stock * price), 0) AS inventory_value,
            COALESCE(SUM(CASE WHEN stock <= 5 THEN 1 ELSE 0 END), 0) AS low_stock_products
        FROM products
        """
    ).fetchone()
    return dict(row)


def category_summary(connection: sqlite3.Connection) -> list[dict[str, object]]:
    rows = connection.execute(
        """
        SELECT
            category,
            COUNT(*) AS products,
            COALESCE(SUM(stock), 0) AS stock,
            COALESCE(SUM(stock * price), 0) AS value
        FROM products
        GROUP BY category
        ORDER BY value DESC
        """
    ).fetchall()
    return [dict(row) for row in rows]
