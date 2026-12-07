from dataclasses import dataclass
from pathlib import Path

from gyomu_infra.filesystem.file_io import get_file_stat
from gyomu_schema.error.config import ConfigError
from pydantic import BaseModel
from returns.result import Failure, Result, Success

from gyomu_config.cache.base import _ConfigCache


@dataclass(frozen=True)
class FileState:
    """Represents the state of a configuration file including modification time and
    size.
    """

    mtime_ns: int
    """File modification time in nanoseconds."""

    size: int
    """File size in bytes."""


@dataclass(frozen=True)
class FileConfigCacheKey:
    """Represents a cache key consisting of a file path and configuration type."""

    path: Path
    """Path to the configuration file."""

    config_type: type[BaseModel]
    """Pydantic model class representing the configuration type."""


class FileCacheValidator:
    """Validates and retrieves file-based configuration cache states."""

    def get_state(
        self,
        key: FileConfigCacheKey,
    ) -> Result[FileState | None, ConfigError]:
        """Retrieves the current file state for the given cache key.

        Args:
            key (FileConfigCacheKey): Cache key containing the file path and
                configuration type.

        Returns:
            Result[FileState | None, ConfigError]: Result containing the file state or
                None if the file does not exist, or a ConfigError on failure.
        """
        stat_result = get_file_stat(key.path)
        if isinstance(stat_result, Failure):
            return stat_result.alt(
                lambda error: ConfigError(
                    message="fail to get file state", phase="load", source="json"
                ).chain(error)
            )
        stat = stat_result.unwrap()
        if stat is None:
            return Success(stat)

        return Success(
            FileState(
                mtime_ns=stat.st_mtime_ns,
                size=stat.st_size,
            )
        )

    def is_valid(
        self,
        cached_state: FileState,
        current_state: FileState,
    ) -> bool:
        """Checks whether the cached file state is still valid by comparing it with the
        current state.

        Args:
            cached_state (FileState): Previously cached file state.
            current_state (FileState): Current file state.

        Returns:
            bool: True if the cached state matches the current state, otherwise False.
        """
        return cached_state == current_state


class FileConfigCache[T: BaseModel](_ConfigCache[T, FileConfigCacheKey, FileState]):
    """Provides a file-based configuration cache implementation."""

    def __init__(self) -> None:
        super().__init__(FileCacheValidator())
