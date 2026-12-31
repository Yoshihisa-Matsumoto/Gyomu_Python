# error/edit.py

from collections.abc import Mapping

from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath

from gyomu_python_code.error.base import PythonCodeError


class PythonCodeEditError(PythonCodeError):
    """Represents an error encountered while editing Python code."""

    def __init__(
        self,
        message: str,
        *,
        file_path: ProjectRelativePath,
        target_identity: DeclarationIdentity | None = None,
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            details=details,
        )
        self.file_path = file_path
        self.target_identity = target_identity
