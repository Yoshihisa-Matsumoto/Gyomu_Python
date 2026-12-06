from collections.abc import Mapping

from project_a.models import UserSummary
from project_b.error import TestingError
from project_b.models import ProductModel
from project_b.non_models import NonHelper


def create_non_helper(id: str, name: str) -> NonHelper:
    return NonHelper(id=id, name=name)


def create_product_model(
    price: float = 1.3, product_id: int = 1, name: str = "Example Product"
) -> ProductModel:
    return ProductModel(price=price, product_id=product_id, name=name)


def create_testing_error(
    message: str = "test", details: Mapping[str, object] | None = None
) -> TestingError:
    return TestingError(message=message, details=details)


def create_product_model2(id: int, name: str) -> list[ProductModel]:
    return [ProductModel(product_id=id, name=name, price=1)]


def build_user_summary() -> UserSummary:
    return UserSummary(user_id=1, display_name="ab")
