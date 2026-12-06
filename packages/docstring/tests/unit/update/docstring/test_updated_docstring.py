from gyomu_docstring.update.docstring.updated_docstring import UpdatedDocstring
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.python_helpers import (
    create_docstring_analysis,
    simple_create_declaration_identity,
)


class TestUpdatedDocstring:
    def test(self) -> None:
        _assert_json_round_trip(
            UpdatedDocstring,
            UpdatedDocstring(
                identity=simple_create_declaration_identity("ID1"),
                docstring=create_docstring_analysis(summary="ABCDE##FA"),
            ),
        )
