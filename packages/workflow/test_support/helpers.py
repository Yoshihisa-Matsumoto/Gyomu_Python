from collections.abc import Mapping
from pathlib import Path

from gyomu_config.manager import ConfigManager
from gyomu_python_analysis.analysis.initialize import initialize_project_context
from gyomu_python_analysis.project.context import ProjectContext, WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.models import (
    LiteralValueType,
    PackageType,
    PrimitiveType,
    SymbolType,
)
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    WorkspaceRelativePath,
)
from gyomu_schema.schemas.snapshot.types import ProjectSnapshot
from gyomu_schema.schemas.testing.helper import ParameterInfo
from gyomu_schema.schemas.types import FullPath
from gyomu_test.helper.defaults.requirements import MissingParameterDefault
from gyomu_workflow.project.error import (
    PyProjectStructureErrorKind,
    PyProjectStructureValidationError,
    PyProjectStructureValidationErrors,
)
from gyomu_workflow.snapshot.checkpoint import (
    Checkpoint,
    Fingerprints,
    InputFingerprint,
    PipelineStep,
    SnapshotActionResult,
)
from gyomu_workflow.snapshot.error import SnapshotRequestValidationError
from gyomu_workflow.snapshot.models import (
    DocstringExecutionOption,
    FileFilter,
    SnapshotActionOption,
    SnapshotExecutionOption,
    SnapshotRequest,
    SnapshotTarget,
    SnapshotTargetOption,
)
from gyomu_workflow.test.helpers._internal.models import (
    DefaultBaseTypeConfigPlaceContext,
    DefaultPackageTypeConfigPlaceContext,
    DefaultPrimitiveLiteralTypeConfigPlaceContext,
    DefaultPrimitiveLiteralTypeParameterContext,
    DefaultSymbolTypeConfigPlaceContext,
    DefaultTypeParameterContext,
)

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_literal_value_type,
    create_package_type,
    create_primitive_type,
    create_symbol_type,
    create_workspace_project,
)
from packages.schema.test_support.helpers import (
    create_project_snapshot,
)
from packages.schema.test_support.python_helpers import (
    simple_create_declaration_identity,
)
from packages.schema.test_support.testing_helpers import create_parameter_info
from packages.test.test_support.helpers import create_missing_parameter_default

MONOREPO_FIXTURES_ROOT = FullPath(Path(__file__).parent / "monorepo_fixtures")


def build_test_project_structure(
    project_root: Path,
    files: dict[str, str],
) -> ProjectContext:
    pyproject = """
[project]
name = "test-project"
version = "0.1.0"
requires-python = ">=3.13"
""".strip()

    (project_root / "pyproject.toml").write_text(pyproject)

    for relative_path, content in files.items():
        file_path = project_root / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)

    return initialize_project_context(
        project_root=FullPath(project_root),
        source_root=ProjectRelativePath(Path("src")),
    ).unwrap()


def create_file_filter(pattern: str = "test") -> FileFilter:
    return FileFilter(pattern=pattern)


def create_snapshot_target_option(
    all: bool = False, file_filter: FileFilter | None = None
) -> SnapshotTargetOption:
    return SnapshotTargetOption(all=all, file_filter=file_filter)


def create_docstring_execution_ption(
    enabled: bool = True, log_keyword: str | None = None
) -> DocstringExecutionOption:
    return DocstringExecutionOption(enabled=enabled, log_keyword=log_keyword)


def create_snapshot_action_option(
    docstring: DocstringExecutionOption = create_docstring_execution_ption(),  # noqa: B008
    project_context: bool = False,
    unit_test: bool = False,
) -> SnapshotActionOption:
    return SnapshotActionOption(
        docstring=docstring, project_context=project_context, unit_test=unit_test
    )


def create_snapshot_execution_option(
    commit: bool = True,
    target: SnapshotTargetOption = create_snapshot_target_option(),  # noqa: B008
    action: SnapshotActionOption = create_snapshot_action_option(),  # noqa: B008
) -> SnapshotExecutionOption:
    return SnapshotExecutionOption(commit=commit, target=target, action=action)


def create_input_fingerprint(
    paths: tuple[ProjectRelativePath, ...]
    | tuple[WorkspaceRelativePath, ...] = tuple(),
    hash: str = "ABC",
) -> InputFingerprint:
    return InputFingerprint(paths=paths, hash=hash)


def create_fingerprints(
    deleted_files: frozenset[ProjectRelativePath] = frozenset(),
    source_fingerprint: InputFingerprint = create_input_fingerprint(  # noqa: B008
        paths=(ProjectRelativePath(Path("src/a.py")),),  # noqa: B008
        hash="SOURCE_HASH***",  # noqa: B008
    ),  # noqa: B008
    project_fingerprint: InputFingerprint = create_input_fingerprint(  # noqa: B008
        paths=(ProjectRelativePath(Path("pyproject.toml")),),  # noqa: B008
        hash="PROJECT_HASH***",  # noqa: B008
    ),
    workspace_fingerprint: InputFingerprint = create_input_fingerprint(  # noqa: B008
        paths=(WorkspaceRelativePath(Path(".gyomu/knowledge/Package.yaml")),),  # noqa: B008
        hash="WORKSPACE_HASH***",  # noqa: B008
    ),  # noqa: B008
) -> Fingerprints:
    return Fingerprints(
        deleted_files=deleted_files,
        source_fingerprint=source_fingerprint,
        project_fingerprint=project_fingerprint,
        workspace_fingerprint=workspace_fingerprint,
    )


def create_snapshot_target(
    files: frozenset[ProjectRelativePath] = frozenset(),
    deleted_files: frozenset[ProjectRelativePath] = frozenset(),
    snapshot: ProjectSnapshot = create_project_snapshot(),  # noqa: B008
) -> SnapshotTarget:
    return SnapshotTarget(files=files, deleted_files=deleted_files, snapshot=snapshot)


def create_checkpoint(
    package: str = "test-package",
    completed_steps: tuple[PipelineStep, ...] = tuple(),
    fingerprints: Fingerprints = create_fingerprints(),
) -> Checkpoint:
    return Checkpoint(
        package=package,
        completed_steps=completed_steps,
        fingerprints=fingerprints,
    )


def create_py_project_structure_validation_error(
    message: str = "test",
    kind: PyProjectStructureErrorKind = PyProjectStructureErrorKind.MISSING_INIT_FILE,
    path: ProjectRelativePath = ProjectRelativePath(Path("src/foo")),
    details: Mapping[str, object] | None = None,
) -> PyProjectStructureValidationError:
    return PyProjectStructureValidationError(
        message=message, kind=kind, path=path, details=details
    )


def create_py_project_structure_validation_errors(
    message: str = "Invalid structure on project",
    project_name: str = "test-project",
    errors: tuple[PyProjectStructureValidationError, ...] = (
        create_py_project_structure_validation_error(),
    ),
    details: Mapping[str, object] | None = None,
) -> PyProjectStructureValidationErrors:
    return PyProjectStructureValidationErrors(
        message=message, project_name=project_name, errors=errors, details=details
    )


def create_default_type_parameter_context(
    model_identity: DeclarationIdentity = simple_create_declaration_identity("test"),
    parameter: MissingParameterDefault = create_missing_parameter_default(),
    workspace_context: WorkspaceContext = build_workspace_context(),
    project_context: ProjectContext = build_project_context(),
    config_manager: ConfigManager = ConfigManager(),
) -> DefaultTypeParameterContext:
    return DefaultTypeParameterContext(
        model_identity=model_identity,
        parameter=parameter,
        workspace_context=workspace_context,
        project_context=project_context,
        config_manager=config_manager,
    )


def create_default_primitive_literal_type_parameter_context(
    model_identity: DeclarationIdentity = simple_create_declaration_identity("test"),
    parameter: MissingParameterDefault = create_missing_parameter_default(),
    workspace_context: WorkspaceContext = build_workspace_context(),
    project_context: ProjectContext = build_project_context(),
    config_manager: ConfigManager = ConfigManager(),
    resolved_type: PrimitiveType | LiteralValueType = create_primitive_type(),
) -> DefaultPrimitiveLiteralTypeParameterContext:
    return DefaultPrimitiveLiteralTypeParameterContext(
        model_identity=model_identity,
        parameter=parameter,
        workspace_context=workspace_context,
        project_context=project_context,
        config_manager=config_manager,
        resolved_type=resolved_type,
    )


def create_default_primitive_literal_type_config_place_context(
    parameter: ParameterInfo = create_parameter_info(),
    workspace_context: WorkspaceContext = build_workspace_context(),
    test_project_context: ProjectContext = build_project_context(),
    resolved_type: PrimitiveType | LiteralValueType = create_literal_value_type(),
) -> DefaultPrimitiveLiteralTypeConfigPlaceContext:
    return DefaultPrimitiveLiteralTypeConfigPlaceContext(
        parameter=parameter,
        workspace_context=workspace_context,
        test_project_context=test_project_context,
        resolved_type=resolved_type,
    )


def create_default_symbol_type_config_place_context(
    parameter: ParameterInfo = create_parameter_info(),
    workspace_context: WorkspaceContext = build_workspace_context(),
    test_project_context: ProjectContext = build_project_context(),
    resolved_type: SymbolType = create_symbol_type(),
    model_project_context: ProjectContext | None = None,
) -> DefaultSymbolTypeConfigPlaceContext:
    return DefaultSymbolTypeConfigPlaceContext(
        parameter=parameter,
        workspace_context=workspace_context,
        test_project_context=test_project_context,
        resolved_type=resolved_type,
        model_project_context=model_project_context,
    )


def create_default_package_type_config_place_context(
    parameter: ParameterInfo = create_parameter_info(),
    workspace_context: WorkspaceContext = build_workspace_context(),
    test_project_context: ProjectContext = build_project_context(),
    resolved_type: PackageType = create_package_type(),
    model_project_context: ProjectContext | None = None,
) -> DefaultPackageTypeConfigPlaceContext:
    return DefaultPackageTypeConfigPlaceContext(
        parameter=parameter,
        workspace_context=workspace_context,
        test_project_context=test_project_context,
        resolved_type=resolved_type,
        model_project_context=model_project_context,
    )


def create_snapshot_action_result(
    checkpoint: Checkpoint = create_checkpoint(),
    snapshot: ProjectSnapshot | None = None,
) -> SnapshotActionResult:
    return SnapshotActionResult(
        checkpoint=checkpoint,
        snapshot=snapshot,
    )


def create_docstring_execution_option(
    enabled: bool = False,
    log_keyword: str | None = None,
) -> DocstringExecutionOption:
    return DocstringExecutionOption(
        enabled=enabled,
        log_keyword=log_keyword,
    )


def create_snapshot_request(
    repository_root_path: FullPath = FullPath(Path("src")),
    project_context: ProjectContext = build_project_context(),
    option: SnapshotExecutionOption = create_snapshot_execution_option(),
    project: WorkspaceProject = create_workspace_project(),
    workspace: WorkspaceContext = build_workspace_context(),
) -> SnapshotRequest:
    return SnapshotRequest(
        repository_root_path=repository_root_path,
        project_context=project_context,
        option=option,
        project=project,
        workspace=workspace,
    )


def create_default_base_type_config_place_context(
    parameter: ParameterInfo = create_parameter_info(),
    workspace_context: WorkspaceContext = build_workspace_context(),
    test_project_context: ProjectContext = build_project_context(),
) -> DefaultBaseTypeConfigPlaceContext:
    return DefaultBaseTypeConfigPlaceContext(
        parameter=parameter,
        workspace_context=workspace_context,
        test_project_context=test_project_context,
    )


def create_snapshot_request_validation_error(
    message: str = "test",
    code: str = "test",
    field: str | None = None,
    expected: object | None = None,
    actual: object | None = None,
    details: Mapping[str, object] | None = None,
) -> SnapshotRequestValidationError:
    return SnapshotRequestValidationError(
        message=message,
        code=code,
        field=field,
        expected=expected,
        actual=actual,
        details=details,
    )
