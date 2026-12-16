from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from gyomu_schema.error.base import BaseError
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath
from gyomu_schema.schemas.types import FullPath


@dataclass
class FunctionInformation:
    """Represents information about a function including its name and file path."""

    function_name: str
    """The name of the function."""

    file_path: ProjectRelativePath
    """The project-relative path to the file containing the function."""


@dataclass(frozen=True)
class DuplicateHelper:
    """Represents helper information for duplicate declarations."""

    target_identity: DeclarationIdentity
    """The declaration identity of the duplicate."""

    functions: tuple[FunctionInformation, ...]
    """Tuple of function information associated with the duplicate."""


@dataclass(frozen=True)
class MissingTypeAnnotation(Exception):
    """Exception raised when a type annotation is missing."""

    identity: DeclarationIdentity
    """The declaration identity missing a type annotation."""


@dataclass(frozen=True)
class InvalidReference(Exception):
    """Exception raised when an invalid reference is encountered."""

    identity: DeclarationIdentity
    """The declaration identity with the invalid reference."""

    reference: str
    """The invalid reference string."""


FileInventoryInvalidReason = Literal[
    "invalid_test_filename", "invalid_test_path", "multiple_module_paths"
]


@dataclass(frozen=True)
class FileInventoryError(Exception):
    """Exception raised when file inventory errors occur, containing path, missing
    annotations, and reference errors.
    """

    project_relative_path: ProjectRelativePath
    """The project-relative path associated with the file inventory error."""

    missing_annotations: tuple[MissingTypeAnnotation, ...]
    """Tuple of missing type annotation errors."""

    reference_errors: tuple[InvalidReference, ...]
    """Tuple of invalid reference errors."""
    invalid_reason: FileInventoryInvalidReason | None = None


class ProjectInventoryError(BaseError):
    """Exception raised when project inventory validation fails, containing project
    details, error files, and duplicates.
    """

    project_name: str
    project_root: FullPath
    error_files: tuple[FileInventoryError, ...]
    duplicates: tuple[DuplicateHelper, ...]

    def __init__(
        self,
        message: str,
        *,
        project_name: str,
        project_root: FullPath,
        error_files: tuple[FileInventoryError, ...],
        duplicates: tuple[DuplicateHelper, ...],
        context: str | None = None,
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            context=context,
            details=details,
        )
        self.project_name = project_name
        self.project_root = project_root
        self.error_files = error_files
        self.duplicates = duplicates
