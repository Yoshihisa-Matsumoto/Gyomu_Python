from enum import StrEnum

from pydantic import BaseModel

from gyomu_schema.schemas.python.types import PythonPath, SymbolId


class ImportKind(StrEnum):
    """Enumeration representing the kind of import.

    Defines the kind of import, distinguishing between module-level and symbol-level
    imports.
    """

    MODULE = "module"
    """Represents a module import."""

    SYMBOL = "symbol"
    """Represents a symbol import."""


class ImportAnalysis(BaseModel):
    """Represents analysis of an import statement.

    Contains detailed information about an import statement, including its local name,
    imported name, and kind.
    """

    local_name: str
    """The local alias or name used in the code."""

    imported_name: str
    """The actual name being imported from the module."""

    kind: ImportKind
    """The kind of import (module or symbol)."""

    start_line: int
    """The starting line number of the import statement.

    The starting line number of the import statement.
    """
    end_line: int
    """The ending line number of the import statement.

    The ending line number of the import statement.
    """

    def get_module_path(self) -> PythonPath:
        """Extracts and returns the module path for the import.

        Extracts and returns the module path for the import.

        Returns:
            PythonPath: The corresponding PythonPath for the import.
        """
        if self.kind == ImportKind.MODULE:
            return PythonPath(self.imported_name)

        if "." not in self.imported_name:
            return PythonPath("")

        module_name, _ = self.imported_name.rsplit(".", maxsplit=1)
        return PythonPath(module_name)

    def get_symbol_id(self) -> SymbolId | None:
        """Extracts and returns the symbol ID if the import represents a symbol.

        Extracts and returns the symbol ID if the import represents a symbol.

        Returns:
            SymbolId | None: The SymbolId if applicable, otherwise None.
        """
        if self.kind != ImportKind.SYMBOL:
            return None

        if "." not in self.imported_name:
            return None

        module_path, symbol_name = self.imported_name.rsplit(".", maxsplit=1)
        return SymbolId(f"{module_path}::{symbol_name}")
