from gyomu_docstring.update.docstring.file_update_plan import (
    FileUpdatePlan,
    FileUpdatePlanEntry,
)
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.python_helpers import (
    create_source_location,
    simple_create_declaration_identity,
)


class TestFileUpdatePlanEntry:
    def test(self) -> None:
        _assert_json_round_trip(
            FileUpdatePlanEntry,
            FileUpdatePlanEntry(
                identity=simple_create_declaration_identity(id="TestID"),
                location=create_source_location(start_line=1),
                new_text="ABCDEF###",
            ),
        )


class TestFileUpdatePlan:
    def test(self) -> None:
        _assert_json_round_trip(
            FileUpdatePlan,
            FileUpdatePlan(
                items=(
                    FileUpdatePlanEntry(
                        identity=simple_create_declaration_identity(id="TestID"),
                        location=create_source_location(start_line=1),
                        new_text="ABCDEF###",
                    ),
                    FileUpdatePlanEntry(
                        identity=simple_create_declaration_identity(id="TestID2"),
                        location=create_source_location(start_line=3),
                        new_text="ABCDEFEFE###",
                    ),
                )
            ),
        )
