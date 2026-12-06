from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.python_helpers import (
    create_source_location,
    create_type_alias_analysis,
)


class TestTypeAliasAnalysis:
    def test(self) -> None:
        _assert_json_round_trip(
            TypeAliasAnalysis,
            create_type_alias_analysis(indent=0, location=create_source_location()),
        )
