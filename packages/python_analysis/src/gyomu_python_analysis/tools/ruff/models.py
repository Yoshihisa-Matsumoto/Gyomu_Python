from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RuffCheckConfig:
    """Configuration model for Ruff check executions."""

    target: Path
    """Target path to analyze."""

    working_directory: Path
    """Working directory for the check execution."""


@dataclass(frozen=True)
class RuffCheckResult:
    """Result model for Ruff check executions."""

    name: str
    """Name of the check."""

    diagnostics: tuple[str, ...]
    """Collection of diagnostic messages."""

    details: Mapping[str, object] | None = None
    """Optional detailed check information."""

    skipped_reason: str | None = None
    """Reason why the check was skipped, if applicable."""

    @property
    def success(self) -> bool:
        return not self.diagnostics

    """Indicates whether the check succeeded without diagnostics."""

    @property
    def skipped(self) -> bool:
        return self.skipped_reason is not None

    """Indicates whether the check was skipped."""
