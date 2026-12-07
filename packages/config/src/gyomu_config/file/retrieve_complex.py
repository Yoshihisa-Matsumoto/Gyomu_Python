from gyomu_schema.error.config import ConfigError
from pydantic import BaseModel
from returns.result import Failure, Result

from gyomu_config.file.internal.retrieve import (
    retrieve_single_config,
)
from gyomu_config.request import ComplexConfigRequest, _ResolvedPathRequest


def retrieve_complex_config[T: BaseModel, C](
    request: ComplexConfigRequest[T, C],
) -> Result[T | None, ConfigError]:
    """Retrieve and merge complex configuration from multiple paths.

    Retrieves and merges multiple configuration sources based on the provided complex
    configuration request.

    Args:
        request (ComplexConfigRequest[T, C]): The complex configuration request
            containing paths resolver, context, config type, merge policy, and default
            value.

    Returns:
        Result[T | None, ConfigError]: A Result containing the merged configuration of
            type T or None on success, or a ConfigError on failure.
    """
    paths_result = request.paths_resolver.get_paths(request.context)

    if isinstance(paths_result, Failure):
        return paths_result

    configs: list[T] = []

    for path in paths_result.unwrap():
        config_result = retrieve_single_config(
            request=_ResolvedPathRequest(
                config_type=request.config_type,
                path=path,
            )
        )

        if isinstance(config_result, Failure):
            return config_result

        config = config_result.unwrap()

        if config is not None:
            configs.append(config)

    return request.merge_policy.merge(
        configs=tuple(configs),
        default=request.default_value,
    )
