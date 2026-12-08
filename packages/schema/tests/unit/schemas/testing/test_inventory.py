from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestItem,
)
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.testing_helpers import (
    create_source_inventory,
    create_source_inventory_item,
    create_test_case,
    create_test_item,
)


class TestTestCase:
    def test(self) -> None:
        _assert_json_round_trip(TestCase, create_test_case())


class TestTestItem:
    def test(self) -> None:
        _assert_json_round_trip(TestItem, create_test_item())


class TestSourceInventoryItem:
    def test(self) -> None:
        _assert_json_round_trip(SourceInventoryItem, create_source_inventory_item())


class TestSourceInventory:
    def test(self) -> None:
        _assert_json_round_trip(SourceInventory, create_source_inventory())
