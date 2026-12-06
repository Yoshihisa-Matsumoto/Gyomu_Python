from gyomu_docstring.update.docstring.rendered_symbol import RenderedSymbolDocstring
from gyomu_schema.utility.serialization import _assert_json_round_trip

from packages.schema.test_support.python_helpers import (
    create_source_location,
    simple_create_declaration_identity,
)


class TestRenderedSymbolDocstring:
    def test(self) -> None:
        _assert_json_round_trip(
            RenderedSymbolDocstring,
            RenderedSymbolDocstring(
                identity=simple_create_declaration_identity("ID1"),
                docstring="ABCDE",
                location=create_source_location(),
            ),
        )
