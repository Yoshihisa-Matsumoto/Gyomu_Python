from gyomu_infra.filesystem.file_io import read_json
from gyomu_schema.error.config import ConfigError
from pydantic import BaseModel
from returns.result import Failure, Result, Success

from gyomu_config.request import _ResolvedPathRequest


def retrieve_single_config[T: BaseModel](
    request: _ResolvedPathRequest[T],
) -> Result[T | None, ConfigError]:
    """Retrieves a single configuration from the given resolved path request if the file
    exists.

    Args:
        request (_ResolvedPathRequest[T]): The resolved path request containing
            configuration metadata and target model type.

    Returns:
        Result[T | None, ConfigError]: A Result containing the parsed configuration
            model or None if the file does not exist, or a ConfigError on failure.
    """
    if not request.path.exists():
        return Success(None)
    return _load_single_config(request)


def retrieve_mandatory_single_config[T: BaseModel](
    request: _ResolvedPathRequest[T],
) -> Result[T, ConfigError]:
    """Retrieves a mandatory single configuration from the given resolved path request,
    returning an error if the file does not exist.

    Args:
        request (_ResolvedPathRequest[T]): The resolved path request containing
            configuration metadata and target model type.

    Returns:
        Result[T, ConfigError]: A Result containing the parsed configuration model, or a
            ConfigError if the file does not exist or fails to load.
    """
    if not request.path.exists():
        return Failure(
            ConfigError("config file not exist", phase="path-resolve", source="json")
        )
    return _load_single_config(request)


def _load_single_config[T: BaseModel](
    request: _ResolvedPathRequest[T],
) -> Result[T, ConfigError]:
    """Loads a single configuration file from the given resolved path request.

    Args:
        request (_ResolvedPathRequest[T]): The resolved path request containing
            configuration metadata and target model type.

    Returns:
        Result[T, ConfigError]: A Result containing the loaded configuration model, or a
            ConfigError if reading fails.
    """
    return read_json(path=request.path, model_type=request.config_type).alt(
        lambda error: ConfigError(
            source="json", message="fail to read config file", phase="load"
        ).chain(error)
    )
