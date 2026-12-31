from dataclasses import dataclass
from typing import Protocol

from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.location import SourceLocation
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath


@dataclass(frozen=True)
class PythonCodeTarget:
    target_identity: DeclarationIdentity
    existing_location: SourceLocation | None


@dataclass(frozen=True)
class PythonCodeSourceRange:
    start_index: int
    end_index: int


@dataclass(frozen=True)
class PythonFileCodeTargetCollection:
    file_path: ProjectRelativePath
    file_analysis_context: FileAnalysisContext | None
    targets: tuple[PythonCodeTarget, ...]


@dataclass(frozen=True)
class PythonSourceCode:
    lines: tuple[str, ...]


class PythonCodeGenerator[T](Protocol):
    def generate(
        self,
        target: PythonCodeTarget,
        context: T,
    ) -> str: ...
