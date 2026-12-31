from collections.abc import Mapping

from gyomu_schema.error.base import BaseError, caller_context
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
)


class PythonCodeTargetResolveError(BaseError):
    """Represents an error encountered while resolving Python code targets."""

    def __init__(
        self,
        message: str,
        *,
        file_path: ProjectRelativePath,
        invalid_target_identities: tuple[DeclarationIdentity, ...] = (),
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            context=caller_context(),
            details=details,
        )
        self.file_path = file_path
        self.invalid_target_identities = invalid_target_identities
