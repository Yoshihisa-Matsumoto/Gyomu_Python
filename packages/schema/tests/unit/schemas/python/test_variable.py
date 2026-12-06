from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.python_helpers import (
    create_pydantic_field_analysis,
    create_source_location,
    create_variable_analysis,
    simple_create_declaration_identity,
)


class TestVariableAnalysis:
    def test(self) -> None:
        _assert_json_round_trip(
            VariableAnalysis,
            create_variable_analysis(
                indent=0,
                location=create_source_location(),
                name="var1",
                identity=simple_create_declaration_identity("var1"),
                value_source="int",
                pydantic=create_pydantic_field_analysis(
                    required=False,
                    default_source="None",
                    description="This is test",
                    alias="Alias",
                ),
            ),
        )
