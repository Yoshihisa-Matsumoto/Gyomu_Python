from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from gyomu_schema.schemas.python.types import (
    DeclarationId,
    SourceRelativePath,
    SymbolId,
)


class TestFileMappingCriteriaForSymbols(BaseModel):
    target_symbol_ids: tuple[SymbolId, ...]
    __test__: bool = False


class TestFileMappingCriteriaForMethods(BaseModel):
    target_symbol_id: SymbolId
    target_declaration_ids: tuple[DeclarationId, ...]
    __test__: bool = False


class TestFileMapping(BaseModel):
    file: Path
    criteria: TestFileMappingCriteriaForSymbols | TestFileMappingCriteriaForMethods
    __test__: bool = False


class SourceFileMapping(BaseModel):
    source_file_path: SourceRelativePath

    test_files_by_mode: dict[
        Literal["unit", "integration"],
        tuple[TestFileMapping, ...],
    ]


class SourceFileMappings(BaseModel):
    mappings: tuple[SourceFileMapping, ...]
