from dataclasses import dataclass
from typing import Literal

from gyomu_schema.schemas.python.symbol import MemberAnalysis, SymbolAnalysis
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath


@dataclass(frozen=True)
class TestCase:
    """A single test case."""

    test_case_identity: DeclarationIdentity
    __test__: bool = False


@dataclass(frozen=True)
class TestItem:
    """A test class associated with a source symbol."""

    test_file_path: ProjectRelativePath
    test_kind: Literal["unit", "integration", "out-of-scope"]
    test_class_identity: DeclarationIdentity
    test_cases: tuple[TestCase, ...]
    __test__: bool = False


@dataclass(frozen=True)
class TestFunctionItem:
    """A top-level test function."""

    test_file_path: ProjectRelativePath
    test_kind: Literal["unit", "integration", "out-of-scope"]
    test_case: TestCase
    __test__: bool = False


@dataclass(frozen=True)
class SourceInventoryItem:
    """A testable source symbol and its associated tests."""

    target_symbol: SymbolAnalysis | MemberAnalysis
    test_items: tuple[TestItem, ...]


@dataclass(frozen=True)
class SourceInventory:
    """Inventory of testable symbols in a source file."""

    source_file_path: ProjectRelativePath
    items: tuple[SourceInventoryItem, ...]
    unknown_items: tuple[TestItem, ...]
    unknown_cases: tuple[TestFunctionItem, ...]
