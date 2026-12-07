from dataclasses import dataclass
from typing import Literal

from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.import_analysis import ImportAnalysis
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.symbol import SymbolAnalysis
from gyomu_schema.schemas.python.types import PythonPath, SymbolId


@dataclass(frozen=True)
class ResolvedReference:
    """Represents a resolved code reference with its import analysis, module path,
    and optional symbol identifier.
    """

    import_analysis: ImportAnalysis | None
    """Optional import analysis information."""

    module_path: PythonPath
    """Target module path."""

    symbol_id: SymbolId | None
    """Optional target symbol identifier."""


@dataclass(frozen=True)
class ResolvedClass:
    """Represents a successfully resolved class along with its class analysis and
    module analysis.
    """

    symbol: ClassAnalysis
    """Class analysis details."""

    module: ModuleAnalysis
    """Module analysis details."""


type UnresolvedClassReason = Literal[
    "symbol-is-not-class",
    "symbol-not-found-in-module",
    "reference-not-resolved",
]
"""Represents the reason why a class could not be resolved."""


@dataclass(frozen=True)
class ExternalClass:
    """Represents an external class defined by a resolved reference."""

    reference: ResolvedReference
    """Resolved reference to the external class."""


@dataclass(frozen=True)
class UnresolvedClass:
    """Represents an unresolved class with its reference name and resolution failure
    reason.
    """

    reference_name: str
    """Name of the unresolved reference."""

    reason: UnresolvedClassReason
    """Reason why the class could not be resolved."""


type ClassResolution = ResolvedClass | UnresolvedClass | ExternalClass
"""Union type representing various class resolution outcomes."""


@dataclass(frozen=True)
class ClassResolutionCollection:
    """A collection of class resolution results with filtering methods."""

    _collection: tuple[ClassResolution, ...]
    """Internal tuple of class resolution items."""

    def all(self) -> tuple[ClassResolution, ...]:
        """Returns all class resolution items."""

        return self._collection

    def resolved(self) -> tuple[ResolvedClass, ...]:
        """Returns only the successfully resolved class items."""

        return tuple(
            item for item in self._collection if isinstance(item, ResolvedClass)
        )

    def unresolved(self) -> tuple[UnresolvedClass, ...]:
        """Returns only the unresolved class items."""

        return tuple(
            item for item in self._collection if isinstance(item, UnresolvedClass)
        )

    def external(self) -> tuple[ExternalClass, ...]:
        """Returns only the external class items."""

        return tuple(
            item for item in self._collection if isinstance(item, ExternalClass)
        )


@dataclass(frozen=True)
class PrimitiveType:
    """Represents a primitive type associated with a parameter name."""

    primitive_type: str
    """Name of the primitive type."""

    parameter_name: str
    """Associated parameter name."""


@dataclass(frozen=True)
class SymbolType:
    """Represents a symbol type along with its file analysis context."""

    symbol: SymbolAnalysis
    """Symbol analysis details."""

    context: FileAnalysisContext
    """File analysis context."""


@dataclass(frozen=True)
class PackageType:
    """Represents a package type identified by a symbol identifier."""

    symbol_id: SymbolId
    """Symbol identifier of the package."""


@dataclass(frozen=True)
class LiteralValueType:
    """Represents a literal value type associated with a parameter name."""

    value: str | bytes | bool | int | float | complex
    """Literal value."""

    parameter_name: str
    """Associated parameter name."""


type ResolvedType = PrimitiveType | SymbolType | LiteralValueType | PackageType
"""Union type representing various resolved type forms."""

type ReferencedType = SymbolType | PackageType
"""Union type representing referenced types such as symbol types and package types."""
