from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.python_helpers import (
    create_class_analysis,
    create_class_type_alias_analysis,
    create_class_variable_analysis,
    create_inner_class_analysis,
    create_method_analysis,
    create_source_location,
    simple_create_declaration_identity,
)


class TestClassAnalysis:
    def test(self) -> None:
        _assert_json_round_trip(
            ClassAnalysis,
            create_class_analysis(
                indent=0,
                location=create_source_location(),
                name="test1",
                identity=simple_create_declaration_identity("id1"),
                methods=(
                    create_method_analysis(
                        indent=4,
                        location=create_source_location(),
                        identity=simple_create_declaration_identity("method1"),
                    ),
                ),
                variables=(
                    create_class_variable_analysis(
                        indent=4,
                        location=create_source_location(),
                        name="test_var1",
                        identity=simple_create_declaration_identity("id3"),
                    ),
                ),
                type_aliases=(
                    create_class_type_alias_analysis(
                        indent=4,
                        location=create_source_location(),
                        name="test_alias1",
                        identity=simple_create_declaration_identity("id4"),
                    ),
                ),
                inner_classes=(
                    create_inner_class_analysis(
                        indent=4,
                        location=create_source_location(),
                        name="inner1",
                        identity=simple_create_declaration_identity("id5"),
                        methods=(
                            create_method_analysis(
                                indent=4,
                                location=create_source_location(),
                                identity=simple_create_declaration_identity("method23"),
                            ),
                        ),
                    ),
                ),
            ),
        )
