from gyomu_python_analysis.project.context import ProjectContext, WorkspaceProject
from gyomu_python_analysis.project.workspace import (
    WorkspaceContext,
    WorkspaceRootKind,
)
from gyomu_python_analysis.resolve.models import (
    PrimitiveType,
    SymbolType,
)
from gyomu_python_analysis.resolve.project_membership import (
    find_workspace_project,
    is_file_in_project,
)
from gyomu_schema.error.config import ConfigError
from gyomu_schema.schemas.config.test.model_defaults import (
    PackageModelDefaults,
    PrimitiveDefault,
    SymbolDefault,
)
from gyomu_schema.schemas.python.types import DeclarationIdentity
from gyomu_schema.schemas.testing.helper import HelperInventoryItem
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure, Result, Success

from gyomu_test.error.parameter import (
    MissingFunctionParameterDefault,
)
from gyomu_test.helper.defaults.models import (
    PrimitiveDefaultConfigContext,
    SymbolDefaultConfigContext,
)
from gyomu_test.helper.inventory.expected import get_model_kind


def find_missing_function_parameter_defaults(
    inventory: HelperInventoryItem,
) -> tuple[MissingFunctionParameterDefault, ...] | None:
    """Finds parameters in a helper inventory item that are missing default values."""

    missing_function_default_parameters: list[MissingFunctionParameterDefault] = []
    for parameter in inventory.parameters:
        if parameter.default is None:
            missing_function_default_parameters.append(
                MissingFunctionParameterDefault(
                    identity=inventory.target_identity, parameter=parameter
                )
            )

    if len(missing_function_default_parameters) > 0:
        return tuple(missing_function_default_parameters)
    return None


def _get_config_path(root_path: FullPath) -> FullPath:
    """Retrieves the configuration path for a given root path."""

    return root_path / ".gyomu" / "config"


def _get_workspace_config_path(workspace_context: WorkspaceContext) -> FullPath:
    """Retrieves the workspace default configuration file path."""

    return (
        _get_config_path(workspace_context.workspace_root.path)
        / "$Workspace.default.json"
    )


def _get_project_config_path(project_context: ProjectContext) -> FullPath:
    """Retrieves the project default configuration file path."""

    return _get_config_path(project_context.project_root) / "$Package.default.json"


def _get_project_config_path_from_workspace(
    workspace_context: WorkspaceContext, workspace_project: WorkspaceProject
) -> FullPath:
    """Retrieves the project default configuration file path from a workspace context
    and project.
    """
    return (
        _get_config_path(workspace_context.workspace_root.path / workspace_project.path)
        / "$Package.default.json"
    )


class SymbolDefaultResolver:
    """Resolves and extracts configuration paths and defaults for symbols."""

    def get_paths(
        self,
        context: SymbolDefaultConfigContext,
    ) -> Result[tuple[FullPath, ...], ConfigError]:
        """Resolves configuration file paths for a symbol default context."""

        paths: list[FullPath] = []
        type_default = context.type_default
        workspace_context = context.workspace_context
        project_context = context.project_context
        paths.append(_get_project_config_path(context.project_context))

        if isinstance(type_default, SymbolType):
            model_kind_result = get_model_kind(
                symbol=type_default.symbol,
                module=type_default.context.analysis,
                project_context=project_context,
                workspace=workspace_context,
            )
            if isinstance(model_kind_result, Failure):
                return model_kind_result.alt(
                    lambda e: ConfigError(
                        "Failed to determine model kind",
                        source="json",
                        phase="path-resolve",
                        details={"symbol": type_default.symbol.identity},
                    ).chain(e)
                )

            model_kind = model_kind_result.unwrap()
            if model_kind is not None:
                return Success(tuple())
            if is_file_in_project(
                file_context=type_default.context, project_context=project_context
            ):
                workspace_project_result = find_workspace_project(
                    file_context=type_default.context,
                    workspace_context=workspace_context,
                )
                if isinstance(workspace_project_result, Failure):
                    return workspace_project_result.alt(
                        lambda e: ConfigError(
                            "Failed to find workspace project for type default",
                            source="json",
                            phase="path-resolve",
                            details={"symbol": type_default.symbol.identity},
                        ).chain(e)
                    )

                paths.append(
                    _get_project_config_path_from_workspace(
                        workspace_context=workspace_context,
                        workspace_project=workspace_project_result.unwrap(),
                    )
                )

        if workspace_context.workspace_root.kind == WorkspaceRootKind.UV_WORKSPACE:
            paths.append(
                _get_workspace_config_path(workspace_context=workspace_context)
            )

        return Success(tuple(paths))

    def extract(
        self, config: PackageModelDefaults, context: SymbolDefaultConfigContext
    ) -> Result[SymbolDefault | None, ConfigError]:
        """Extracts symbol default configuration from package model defaults."""

        type_default = context.type_default
        identity = (
            type_default.symbol.identity
            if isinstance(type_default, SymbolType)
            else DeclarationIdentity.create_from_symbol_id(type_default.symbol_id)
        )
        model_defaults = config.models_per_module_path.get(identity.get_module_name())

        if model_defaults is None:
            return Success(None)

        return Success(
            next(
                (
                    symbol
                    for symbol in model_defaults.symbols
                    if symbol.symbol_name == identity.get_symbol_name()
                ),
                None,
            )
        )


class WorkspaceSymbolDefaultResolver(SymbolDefaultResolver):
    """Resolves workspace-level configuration paths for symbols."""

    def get_paths(
        self,
        context: SymbolDefaultConfigContext,
    ) -> Result[tuple[FullPath, ...], ConfigError]:
        """Resolves workspace configuration paths for a symbol default context."""

        paths: list[FullPath] = []
        workspace_context = context.workspace_context

        paths.append(_get_workspace_config_path(workspace_context=workspace_context))

        return Success(tuple(paths))


class ProjectSymbolDefaultResolver(SymbolDefaultResolver):
    """Resolves project-level configuration paths for symbols."""

    def get_paths(
        self,
        context: SymbolDefaultConfigContext,
    ) -> Result[tuple[FullPath, ...], ConfigError]:
        """Resolves project configuration paths for a symbol default context."""

        paths: list[FullPath] = []

        paths.append(_get_project_config_path(context.project_context))

        return Success(tuple(paths))


class PrimitiveDefaultResolver:
    """Resolves and extracts configuration paths and defaults for primitive types."""

    def get_paths(
        self,
        context: PrimitiveDefaultConfigContext,
    ) -> Result[tuple[FullPath, ...], ConfigError]:
        """Resolves configuration file paths for a primitive default context."""

        paths: list[FullPath] = []
        paths.append(_get_project_config_path(context.project_context))
        workspace_context = context.workspace_context
        if workspace_context.workspace_root.kind == WorkspaceRootKind.UV_WORKSPACE:
            paths.append(
                _get_workspace_config_path(workspace_context=workspace_context)
            )

        return Success(tuple(paths))

    def extract(
        self, config: PackageModelDefaults, context: PrimitiveDefaultConfigContext
    ) -> Result[PrimitiveDefault | None, ConfigError]:
        """Extracts primitive default configuration from package model defaults."""

        type_default = context.type_default
        # parameter_name = type_default.parameter_name
        type_name = (
            type_default.primitive_type
            if isinstance(type_default, PrimitiveType)
            else type(type_default.value).__name__
        )
        primitives = config.primitives_per_type.get(type_name)
        if primitives is None:
            return Success(None)

        return Success(primitives)


class WorkspacePrimitiveDefaultResolver(PrimitiveDefaultResolver):
    """Resolves workspace-level configuration paths for primitive types."""

    def get_paths(
        self,
        context: PrimitiveDefaultConfigContext,
    ) -> Result[tuple[FullPath, ...], ConfigError]:
        """Resolves workspace configuration paths for a primitive default context."""

        paths: list[FullPath] = []

        paths.append(
            _get_workspace_config_path(workspace_context=context.workspace_context)
        )

        return Success(tuple(paths))


class ProjectPrimitiveDefaultResolver(PrimitiveDefaultResolver):
    """Resolves project-level configuration paths for primitive types."""

    def get_paths(
        self,
        context: PrimitiveDefaultConfigContext,
    ) -> Result[tuple[FullPath, ...], ConfigError]:
        """Resolves project configuration paths for a primitive default context."""

        paths: list[FullPath] = []

        paths.append(_get_project_config_path(context.project_context))

        return Success(tuple(paths))
