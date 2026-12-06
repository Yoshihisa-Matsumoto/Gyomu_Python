from dataclasses import dataclass

from gyomu_config.manager import ConfigManager
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.models import (
    LiteralValueType,
    PackageType,
    PrimitiveType,
    SymbolType,
)
from gyomu_schema.schemas.python.types import DeclarationIdentity
from gyomu_schema.schemas.testing.helper import ParameterInfo
from gyomu_test.helper.defaults.requirements import (
    MissingParameterDefault,
)


@dataclass(frozen=True)
class DefaultTypeParameterContext:
    """Context containing parameter details, workspace, project, and configuration
    manager for default type parameters.
    """

    model_identity: DeclarationIdentity
    """Model identity."""

    parameter: MissingParameterDefault
    """Parameter default value."""

    workspace_context: WorkspaceContext
    """Workspace context."""

    project_context: ProjectContext
    """Project context."""

    config_manager: ConfigManager
    """Configuration manager."""


@dataclass(frozen=True)
class DefaultPrimitiveLiteralTypeParameterContext(DefaultTypeParameterContext):
    """Context for primitive or literal value type parameters, inheriting from
    DefaultTypeParameterContext.
    """

    resolved_type: PrimitiveType | LiteralValueType
    """Resolved primitive or literal type."""

    def parameter_type_name(self) -> str:
        """Returns the string representation of the parameter type."""

        if isinstance(self.resolved_type, PrimitiveType):
            return self.resolved_type.primitive_type

        value = self.resolved_type.value
        return type(value).__name__


@dataclass(frozen=True)
class DefaultBaseTypeConfigPlaceContext:
    """Base context containing parameter information, workspace, and test project
    context for type configuration placement.
    """

    parameter: ParameterInfo
    """Parameter information."""

    workspace_context: WorkspaceContext
    """Workspace context."""

    test_project_context: ProjectContext
    """Test project context."""


@dataclass(frozen=True)
class DefaultPrimitiveLiteralTypeConfigPlaceContext(DefaultBaseTypeConfigPlaceContext):
    """Context for primitive or literal value type configuration placement."""

    resolved_type: PrimitiveType | LiteralValueType
    """Resolved primitive or literal type."""


@dataclass(frozen=True)
class DefaultSymbolTypeConfigPlaceContext(DefaultBaseTypeConfigPlaceContext):
    """Context for symbol type configuration placement with an optional model project
    context.
    """

    resolved_type: SymbolType
    """Resolved symbol type."""

    model_project_context: ProjectContext | None
    """Model project context."""


@dataclass(frozen=True)
class DefaultPackageTypeConfigPlaceContext(DefaultBaseTypeConfigPlaceContext):
    """Context for package type configuration placement with an optional model
    project context.
    """

    resolved_type: PackageType
    """Resolved package type."""

    model_project_context: ProjectContext | None
    """Model project context."""


type DefaultTypeConfigPlaceContext = (
    DefaultPrimitiveLiteralTypeConfigPlaceContext
    | DefaultSymbolTypeConfigPlaceContext
    | DefaultPackageTypeConfigPlaceContext
)
"""Type alias representing any of the default type configuration placement contexts."""
