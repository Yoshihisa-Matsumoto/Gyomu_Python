from collections.abc import Mapping
from pathlib import Path

from gyomu_python_code.error.base import PythonCodeError
from gyomu_python_code.error.edit import PythonCodeEditError
from gyomu_python_code.error.target_resolve import PythonCodeTargetResolveError
from gyomu_python_code.models import (
    PythonCodeSourceRange,
    PythonCodeTarget,
    PythonFileCodeTargetCollection,
    PythonSourceCode,
)
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.location import SourceLocation
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath

from packages.schema.test_support.python_helpers import (
    create_declaration_identity,
)


def create_python_code_target(
    target_identity: DeclarationIdentity = create_declaration_identity(),
    existing_location: SourceLocation | None = None,
) -> PythonCodeTarget:
    return PythonCodeTarget(
        target_identity=target_identity,
        existing_location=existing_location,
    )


def create_python_file_code_target_collection(
    file_path: ProjectRelativePath = ProjectRelativePath(Path("src/user.py")),
    file_analysis_context: FileAnalysisContext | None = None,
    targets: tuple[PythonCodeTarget, ...] = (),
) -> PythonFileCodeTargetCollection:
    return PythonFileCodeTargetCollection(
        file_path=file_path,
        file_analysis_context=file_analysis_context,
        targets=targets,
    )


def create_python_code_error(
    message: str = "test",
    details: Mapping[str, object] | None = None,
) -> PythonCodeError:
    return PythonCodeError(
        message=message,
        details=details,
    )


def create_python_code_target_resolve_error(
    message: str = "test",
    file_path: ProjectRelativePath = ProjectRelativePath(Path("src/user.py")),
    invalid_target_identities: tuple[DeclarationIdentity, ...] = (),
    details: Mapping[str, object] | None = None,
) -> PythonCodeTargetResolveError:
    return PythonCodeTargetResolveError(
        message=message,
        file_path=file_path,
        invalid_target_identities=invalid_target_identities,
        details=details,
    )


def create_python_code_edit_error(
    message: str = "test",
    file_path: ProjectRelativePath = ProjectRelativePath(Path("src/user.py")),
    target_identity: DeclarationIdentity | None = None,
    details: Mapping[str, object] | None = None,
) -> PythonCodeEditError:
    return PythonCodeEditError(
        message=message,
        file_path=file_path,
        target_identity=target_identity,
        details=details,
    )


def create_python_code_source_range(
    start_index: int = 1,
    end_index: int = 1,
) -> PythonCodeSourceRange:
    return PythonCodeSourceRange(
        start_index=start_index,
        end_index=end_index,
    )


def create_python_source_code(
    lines: tuple[str, ...] = (),
) -> PythonSourceCode:
    return PythonSourceCode(
        lines=lines,
    )
