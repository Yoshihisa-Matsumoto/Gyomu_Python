from gyomu_config.manager import ConfigManager
from gyomu_config.request import (
    ComplexConfigExtractorRequest,
    FirstAvailableStrategy,
    MergePolicy,
)
from gyomu_schema.schemas.config.test.model_defaults import (
    PackageModelDefaults,
    PrimitiveDefault,
    SymbolDefault,
)
from returns.result import Result

from gyomu_test.error.test import GyomuTestError
from gyomu_test.helper.defaults.models import (
    PrimitiveDefaultConfigContext,
    SymbolDefaultConfigContext,
)
from gyomu_test.helper.defaults.resolution import (
    PrimitiveDefaultResolver,
    ProjectPrimitiveDefaultResolver,
    ProjectSymbolDefaultResolver,
    SymbolDefaultResolver,
    WorkspacePrimitiveDefaultResolver,
    WorkspaceSymbolDefaultResolver,
)


def _build_primitive_config_request(
    context: PrimitiveDefaultConfigContext, resolver: PrimitiveDefaultResolver
) -> ComplexConfigExtractorRequest[
    PackageModelDefaults, PrimitiveDefault, PrimitiveDefaultConfigContext
]:
    """Builds a complex configuration extractor request for primitive defaults."""

    return ComplexConfigExtractorRequest[
        PackageModelDefaults, PrimitiveDefault, PrimitiveDefaultConfigContext
    ](
        config_type=PackageModelDefaults,
        context=context,
        paths_resolver=resolver,
        merge_policy=MergePolicy[PrimitiveDefault](strategy=FirstAvailableStrategy()),
        default_value=None,
        extractor=resolver,
    )


def load_primitive_parameter_default_config(
    context: PrimitiveDefaultConfigContext,
    config_manager: ConfigManager,
) -> Result[PrimitiveDefault | None, GyomuTestError]:
    """Loads primitive parameter default configuration using the standard primitive
    default resolver.
    """
    request = _build_primitive_config_request(
        context=context, resolver=PrimitiveDefaultResolver()
    )

    return _internal_load_primitive_parameter_default_config(
        config_manager=config_manager, request=request
    )


def load_workspace_primitive_parameter_default_config(
    context: PrimitiveDefaultConfigContext,
    config_manager: ConfigManager,
) -> Result[PrimitiveDefault | None, GyomuTestError]:
    """Loads workspace-level primitive parameter default configuration using the
    workspace primitive default resolver.
    """

    request = _build_primitive_config_request(
        context=context, resolver=WorkspacePrimitiveDefaultResolver()
    )
    return _internal_load_primitive_parameter_default_config(
        config_manager=config_manager, request=request
    )


def load_project_primitive_parameter_default_config(
    context: PrimitiveDefaultConfigContext,
    config_manager: ConfigManager,
) -> Result[PrimitiveDefault | None, GyomuTestError]:
    """Loads project-level primitive parameter default configuration using the
    project primitive default resolver.
    """

    request = _build_primitive_config_request(
        context=context, resolver=ProjectPrimitiveDefaultResolver()
    )
    return _internal_load_primitive_parameter_default_config(
        config_manager=config_manager, request=request
    )


def _internal_load_primitive_parameter_default_config(
    config_manager: ConfigManager,
    request: ComplexConfigExtractorRequest[
        PackageModelDefaults, PrimitiveDefault, PrimitiveDefaultConfigContext
    ],
) -> Result[PrimitiveDefault | None, GyomuTestError]:
    """Internally executes a primitive parameter default config extraction request."""

    return config_manager.retrieve_extracted_config(request).alt(
        lambda e: GyomuTestError(
            "Failed to load primitive parameter default config"
        ).chain(e)
    )


def _build_symbol_config_request(
    context: SymbolDefaultConfigContext, resolver: SymbolDefaultResolver
) -> ComplexConfigExtractorRequest[
    PackageModelDefaults, SymbolDefault, SymbolDefaultConfigContext
]:
    """Builds a complex configuration extractor request for symbol defaults."""

    return ComplexConfigExtractorRequest[
        PackageModelDefaults, SymbolDefault, SymbolDefaultConfigContext
    ](
        config_type=PackageModelDefaults,
        context=context,
        paths_resolver=resolver,
        merge_policy=MergePolicy[SymbolDefault](strategy=FirstAvailableStrategy()),
        default_value=None,
        extractor=resolver,
    )


def load_symbol_parameter_default_config(
    context: SymbolDefaultConfigContext,
    config_manager: ConfigManager,
) -> Result[SymbolDefault | None, GyomuTestError]:
    """Loads symbol parameter default configuration using the standard symbol default
    resolver.
    """

    request = _build_symbol_config_request(
        context=context, resolver=SymbolDefaultResolver()
    )
    return _internal_load_symbol_parameter_default_config(
        config_manager=config_manager, request=request
    )


def load_workspace_symbol_parameter_default_config(
    context: SymbolDefaultConfigContext,
    config_manager: ConfigManager,
) -> Result[SymbolDefault | None, GyomuTestError]:
    """Loads workspace-level symbol parameter default configuration using the
    workspace symbol default resolver.
    """

    request = _build_symbol_config_request(
        context=context, resolver=WorkspaceSymbolDefaultResolver()
    )
    return _internal_load_symbol_parameter_default_config(
        config_manager=config_manager, request=request
    )


def load_project_symbol_parameter_default_config(
    context: SymbolDefaultConfigContext,
    config_manager: ConfigManager,
) -> Result[SymbolDefault | None, GyomuTestError]:
    """Loads project-level symbol parameter default configuration using the project
    symbol default resolver.
    """

    request = _build_symbol_config_request(
        context=context, resolver=ProjectSymbolDefaultResolver()
    )
    return _internal_load_symbol_parameter_default_config(
        config_manager=config_manager, request=request
    )


def _internal_load_symbol_parameter_default_config(
    config_manager: ConfigManager,
    request: ComplexConfigExtractorRequest[
        PackageModelDefaults, SymbolDefault, SymbolDefaultConfigContext
    ],
) -> Result[SymbolDefault | None, GyomuTestError]:
    """Internally executes a symbol parameter default config extraction request."""

    return config_manager.retrieve_extracted_config(request).alt(
        lambda e: GyomuTestError(
            "Failed to load symbol parameter default config"
        ).chain(e)
    )
