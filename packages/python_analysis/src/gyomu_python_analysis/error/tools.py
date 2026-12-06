from collections.abc import Mapping

from gyomu_schema.error.base import BaseError, caller_context


class ToolConfigError(BaseError):
    """Raised when a tool configuration error occurs."""

    def __init__(
        self,
        message: str,
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            context=caller_context(),
            details=details,
        )


class MypyCheckExecutionError(BaseError):
    """Raised when a Mypy check execution error occurs."""

    command: list[str]
    env: dict[str, str] | None

    def __init__(
        self,
        message: str,
        command: list[str],
        env: dict[str, str] | None,
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            context=caller_context(),
            details=details,
        )
        self.command = command
        self.env = env


class RuffCheckExecutionError(BaseError):
    """Raised when a Ruff check execution error occurs."""

    command: list[str]

    def __init__(
        self,
        message: str,
        command: list[str],
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            context=caller_context(),
            details=details,
        )
        self.command = command
