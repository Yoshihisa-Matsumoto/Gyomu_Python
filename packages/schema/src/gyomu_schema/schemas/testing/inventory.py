from typing import Literal

from pydantic import BaseModel

from gyomu_schema.schemas.python.symbol_base import DeclarationKind
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath


class TestCase(BaseModel):
    """A single test case."""

    test_case_identity: DeclarationIdentity


class TestItem(BaseModel):
    """A test class associated with a source symbol."""

    test_file_path: ProjectRelativePath
    test_kind: Literal["unit", "integration"]
    test_class_identity: DeclarationIdentity
    test_cases: tuple[TestCase, ...]


class SourceInventoryItem(BaseModel):
    """A testable source symbol and its associated tests."""

    target_identity: DeclarationIdentity
    target_kind: DeclarationKind
    test_items: tuple[TestItem, ...]
    unknown_cases: tuple[TestCase, ...]


class SourceInventory(BaseModel):
    """Inventory of testable symbols in a source file."""

    source_file_path: ProjectRelativePath
    items: tuple[SourceInventoryItem, ...]
    unknown_cases: tuple[TestCase, ...]
