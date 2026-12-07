from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path


class MypyTarget(StrEnum):
    """Defines target categories for mypy analysis."""

    SOURCE = "src"
    """Source code target."""

    TESTS = "tests"
    """Tests target."""

    TEST_SUPPORT = "test_support"
    """Test support code target."""


@dataclass(frozen=True)
class MypyCheckConfig:
    """Configuration settings for running mypy checks."""

    targets: tuple[Path, ...]
    """Paths to type-check."""

    config_file: Path
    """Path to the mypy configuration file."""

    cache_dir: Path | None
    """Directory for mypy's cache.

    Gyomu Context:
        None means to disable mypy's cache.
    """
    explicit_package_bases: bool
    """Whether to use explicit package bases."""

    mypy_path: tuple[Path, ...] | None
    """Directories to set in the MYPYPATH environment variable.

    Gyomu Context:
        None means not to set MYPYPATH, preserving its existing environment value.
        An empty tuple means to set MYPYPATH to an empty value.
    """
    working_directory: Path
    """Working directory for executing mypy."""

    target: MypyTarget | None = None
    """Optional specific mypy target being checked."""


@dataclass(frozen=True)
class MypyCheckResult:
    """Result of a single mypy check run containing diagnostics and status."""

    name: str
    """Name of the check result."""

    diagnostics: tuple[str, ...]
    """Diagnostic messages produced during the check."""

    details: Mapping[str, object] | None = None
    """Additional details or metadata for the check."""

    skipped_reason: str | None = None
    """Reason why the check was skipped, if applicable."""

    @property
    def success(self) -> bool:
        return not self.diagnostics

    """Indicates whether the check completed successfully without diagnostics."""

    @property
    def skipped(self) -> bool:
        return self.skipped_reason is not None

    """Indicates whether the check was skipped."""


@dataclass(frozen=True)
class MypyCheckResults:
    """Collection of mypy check results across source, test support, and test
    targets.
    """

    src: MypyCheckResult
    """Check result for source code."""

    test_support: MypyCheckResult
    """Check result for test support code."""

    tests: MypyCheckResult
    """Check result for tests."""


@dataclass(frozen=True)
class MypyCheckReport:
    """Comprehensive report containing mypy check results and aggregate success
    status.
    """

    results: MypyCheckResults
    """Aggregated check results container."""

    @property
    def success(self) -> bool:
        return all(
            not result.diagnostics
            for result in (
                self.results.src,
                self.results.test_support,
                self.results.tests,
            )
        )

    """Indicates whether all checks in the report passed successfully."""
