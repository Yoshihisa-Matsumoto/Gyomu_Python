from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel

class ProductBaseModel(BaseModel):
    """Represent the common product fields."""

    product_id: int
    name: str


class ProductModel(ProductBaseModel):
    """Represent a product."""

    price: float

class CompositeProduct(BaseModel):
    composite_name: str
    products: tuple[ProductBaseModel,...]

@dataclass(frozen=True)
class ProductSummary:
    """Represent a summarized product."""

    product_id: int
    display_name: str

@dataclass(frozen=True)
class GenericsModel[TypeA]:
    member: TypeA


@dataclass(frozen=True)
class FileConfigCacheKey:
    config_type: type[BaseModel]
