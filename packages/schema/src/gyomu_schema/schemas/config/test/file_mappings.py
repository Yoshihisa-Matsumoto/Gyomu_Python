from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    ProjectRelativePath,
    SourceRelativePath,
    SymbolId,
)


class TestFileMappingCriteriaForSymbols(BaseModel):
    __test__ = False
    target_symbol_ids: tuple[SymbolId, ...]


class TestFileMappingCriteriaForMethods(BaseModel):
    __test__ = False
    target_symbol_id: SymbolId
    target_declaration_ids: tuple[DeclarationId, ...]


class TestFileMapping(BaseModel):
    __test__ = False
    file: Path
    criteria: TestFileMappingCriteriaForSymbols | TestFileMappingCriteriaForMethods


class SourceFileMapping(BaseModel):
    source_file_path: SourceRelativePath

    test_files_by_mode: dict[
        Literal["unit", "integration"],
        tuple[TestFileMapping, ...],
    ]


class SourceFileMappings(BaseModel):
    mappings: tuple[SourceFileMapping, ...]


class IndependentTestFile(BaseModel):
    test_file_path: ProjectRelativePath


class IndependentTestFiles(BaseModel):
    files: tuple[IndependentTestFile, ...]


class TestFileConfiguration(BaseModel):
    __test__ = False
    source_file_mappings: SourceFileMappings | None = None
    independent_test_files: IndependentTestFiles | None = None
    excluded_unit_test_targets: tuple[DeclarationIdentity, ...] | None = None
