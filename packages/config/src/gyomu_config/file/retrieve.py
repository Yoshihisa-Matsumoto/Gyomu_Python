from pathlib import Path

from gyomu_schema.error.config import ConfigError
from pydantic import BaseModel
from returns.result import Failure, Result

from gyomu_config.file.internal.retrieve import (
    retrieve_mandatory_single_config,
    retrieve_single_config,
)
from gyomu_config.request import ConfigRequest, _ResolvedPathRequest


def retrieve_config[T: BaseModel, C](
    request: ConfigRequest[T, C],
) -> Result[T | None, ConfigError]:
    """Retrieve a configuration based on a request.

    Retrieves a configuration based on a request containing a path resolver and context.

    Args:
        request (ConfigRequest[T, C]): The configuration request containing
            configuration type, path resolver, and context.

    Returns:
        Result[T | None, ConfigError]: A Result containing the configuration model
            instance or None if not found, or a ConfigError on failure.
    """
    file_path_result = request.path_resolver.get_path(request.context)
    if isinstance(file_path_result, Failure):
        return file_path_result
    file_path = file_path_result.unwrap()
    return retrieve_single_config(
        request=_ResolvedPathRequest[T](config_type=request.config_type, path=file_path)
    )


def retrieve_simple_config[T: BaseModel](
    config_type: type[T], path: Path
) -> Result[T | None, ConfigError]:
    """Retrieve a simple configuration from a file path.

    Retrieves a simple configuration of the specified type from a given file path.

    Args:
        config_type (type[T]): The Pydantic model class representing the configuration
            type.
        path (Path): The file path to retrieve the configuration from.

    Returns:
        Result[T | None, ConfigError]: A Result containing the configuration model
            instance or None if not found, or a ConfigError on failure.
    """
    return retrieve_single_config(
        request=_ResolvedPathRequest[T](config_type=config_type, path=path)
    )


def retrieve_mandatory_config[T: BaseModel](
    config_type: type[T], path: Path
) -> Result[T, ConfigError]:
    """Retrieve a mandatory configuration from a file path.

    Retrieves a mandatory configuration of the specified type from a given file path,
    failing if the configuration is missing or invalid.

    Args:
        config_type (type[T]): The Pydantic model class representing the configuration
            type.
        path (Path): The file path to retrieve the configuration from.

    Returns:
        Result[T, ConfigError]: A Result containing the mandatory configuration model
            instance, or a ConfigError on failure.
    """
    return retrieve_mandatory_single_config(
        request=_ResolvedPathRequest[T](config_type=config_type, path=path)
    )
