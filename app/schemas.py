from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80, examples=["Notebook Lenovo"])
    description: str = Field(default="", max_length=250)
    category: str = Field(min_length=2, max_length=60, examples=["computacion"])
    price: float = Field(ge=0, examples=[599990])
    stock: int = Field(ge=0, examples=[12])


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=250)
    category: str | None = Field(default=None, min_length=2, max_length=60)
    price: float | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)


class StockUpdate(BaseModel):
    operation: Literal["add", "remove"] = Field(examples=["add"])
    quantity: int = Field(gt=0, examples=[5])


class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    category: str
    price: float
    stock: int
    created_at: str
    updated_at: str

    model_config = ConfigDict(from_attributes=True)


class InventorySummary(BaseModel):
    total_products: int
    total_stock: int
    inventory_value: float
    low_stock_products: int


class CategorySummary(BaseModel):
    category: str
    products: int
    stock: int
    value: float
