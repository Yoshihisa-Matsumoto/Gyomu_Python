from gyomu_config.manager import ConfigManager
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.models import (
    LiteralValueType,
    PrimitiveType,
    ReferencedType,
)
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.testing.helper import (
    ParameterInfo,
)


class ParameterConfigurationContext:
    parameter: ParameterInfo
    module_analysis: ModuleAnalysis
    workspace_context: WorkspaceContext
    project_context: ProjectContext
    config_manager: ConfigManager
    class_name: str

    def __init__(
        self,
        parameter: ParameterInfo,
        module_analysis: ModuleAnalysis,
        workspace_context: WorkspaceContext,
        project_context: ProjectContext,
        config_manager: ConfigManager,
        class_name: str,
    ) -> None:
        self.parameter = parameter
        self.module_analysis = module_analysis
        self.workspace_context = workspace_context
        self.project_context = project_context
        self.config_manager = config_manager
        self.class_name = class_name


class PrimitiveDefaultConfigContext:
    type_default: PrimitiveType | LiteralValueType
    workspace_context: WorkspaceContext
    project_context: ProjectContext

    def __init__(
        self,
        type_default: PrimitiveType | LiteralValueType,
        workspace_context: WorkspaceContext,
        project_context: ProjectContext,
    ):
        self.type_default = type_default
        self.workspace_context = workspace_context
        self.project_context = project_context


class SymbolDefaultConfigContext:
    type_default: ReferencedType
    workspace_context: WorkspaceContext
    project_context: ProjectContext

    def __init__(
        self,
        type_default: ReferencedType,
        workspace_context: WorkspaceContext,
        project_context: ProjectContext,
    ):
        self.type_default = type_default
        self.workspace_context = workspace_context
        self.project_context = project_context
