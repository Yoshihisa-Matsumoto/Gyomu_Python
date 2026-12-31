import ast
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, assert_never

from griffe import Class, Function, TypeAlias
from gyomu_infra.logger import logger
from gyomu_python_analysis.analysis.analyzers.ast.symbol import (
    AstClassFunctionKey,
    AstImportKey,
    AstTargetSymbolType,
    get_ast_index,
)
from gyomu_python_analysis.analysis.analyzers.cls import analyze_class
from gyomu_python_analysis.analysis.analyzers.context import (
    DependencyInformation,
    SymbolContext,
    initialize_symbol_context,
)
from gyomu_python_analysis.analysis.analyzers.functions import analyze_function
from gyomu_python_analysis.analysis.analyzers.type_alias import analyze_type_alias
from gyomu_python_analysis.analysis.extract.symbols import (
    SymbolExtractContext,
    _extract_imports,
)
from gyomu_python_analysis.analysis.file.source_file_context import SourceFileContext
from gyomu_python_analysis.analysis.initialize import initialize_project_context
from gyomu_python_analysis.analysis.load import load_module
from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.analysis.load_module import load_module_analysis
from gyomu_python_analysis.analysis.workspace import initialize_workspace_context
from gyomu_python_analysis.error.analysis import AnalysisError, AnalysisPhase
from gyomu_python_analysis.error.resolve import ResolveError
from gyomu_python_analysis.error.tools import (
    MypyCheckExecutionError,
    RuffCheckExecutionError,
    ToolConfigError,
)
from gyomu_python_analysis.project.context import (
    DEFAULT_TEST_PATH,
    PackageRoot,
    ProjectContext,
    PyProjectConfig,
    WorkspaceProject,
)
from gyomu_python_analysis.project.workspace import (
    FileSymbolIndex,
    ProjectSymbolCache,
    WorkspaceContext,
    WorkspaceRoot,
    WorkspaceRootKind,
)
from gyomu_python_analysis.resolve.models import (
    ClassResolution,
    ClassResolutionCollection,
    ExternalClass,
    LiteralValueType,
    PackageType,
    PrimitiveType,
    ResolvedClass,
    ResolvedReference,
    ResolvedType,
    SymbolType,
    UnresolvedClass,
    UnresolvedClassReason,
)
from gyomu_python_analysis.resolve.type_dump import dump_type
from gyomu_python_analysis.resolve.type_reference import resolve_type_analysis
from gyomu_python_analysis.snapshot.models import (
    AnalyzeProjectChangesResult,
)
from gyomu_python_analysis.snapshot.project import ProjectSnapshotWorkspace
from gyomu_python_analysis.tools.mypy.models import (
    MypyCheckConfig,
    MypyCheckReport,
    MypyCheckResult,
    MypyCheckResults,
    MypyTarget,
)
from gyomu_python_analysis.tools.ruff.models import RuffCheckConfig, RuffCheckResult
from gyomu_schema.option.analysis import AnalysisOption
from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.import_analysis import ImportAnalysis
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.symbol import SymbolAnalysis
from gyomu_schema.schemas.python.type.type_analysis import TypeAnalysis
from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SymbolId,
    WorkspaceRelativePath,
)
from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.schemas.snapshot.types import (
    FileAdded,
    FileChange,
    FileDeleted,
    FileSnapshot,
    FileUpdated,
    ProjectSnapshot,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_schema.utility.fromatting import format_object
from returns.result import Failure, Success

from packages.schema.test_support.helpers import create_project_snapshot
from packages.schema.test_support.python_helpers import (
    build_declaration_identity,
    create_class_analysis,
    create_declaration_identity,
    create_file_analysis_context,
    create_module_analysis,
)

TEST_SUPPORT_ROOT = FullPath(Path(__file__).parent)
FIXTURES_ROOT = FullPath(Path(__file__).parent / "fixtures")
MONOREPO_FIXTURES_ROOT = FullPath(Path(__file__).parent / "monorepo_fixtures")


_default_project_config = PyProjectConfig(
    path=WorkspaceRelativePath(Path(".")),
    name="test",
    version="0.1",
    description=None,
    formatter_line_length=88,
    _toml_data={},
)

_default_workspace_path = WorkspaceRelativePath(Path("."))


def create_py_project_config(
    path: WorkspaceRelativePath = WorkspaceRelativePath(Path(".")),  # noqa: B008
    name: str = "test",
    version: str = "1.0",
    description: str | None = "",
    formatter_line_length: int = 88,
    _toml_data: Mapping[str, Any] = {},
) -> PyProjectConfig:
    return PyProjectConfig(
        path=path,
        name=name,
        version=version,
        description=description,
        formatter_line_length=formatter_line_length,
        _toml_data=_toml_data,
    )


def create_package_root(
    path: ProjectRelativePath = ProjectRelativePath(Path("")), module_name: str = "test"
) -> PackageRoot:
    return PackageRoot(path=path, module_name=module_name)


def build_project_context(
    project_root: FullPath = FullPath(Path("/tmp")),
    source_root: ProjectRelativePath = ProjectRelativePath(Path("src")),
    config: PyProjectConfig = create_py_project_config(),
    included_files: frozenset[ProjectRelativePath] = frozenset(),
    package_roots: tuple[PackageRoot, ...] = (
        create_package_root(
            module_name="package", path=ProjectRelativePath(Path("src/package"))
        ),
    ),
    test_root: ProjectRelativePath = DEFAULT_TEST_PATH,
) -> ProjectContext:
    return ProjectContext(
        project_root=project_root,
        source_root=source_root,
        config=config,
        included_files=included_files,
        package_roots=package_roots,
        test_root=test_root,
    )


def create_workspace_project(
    path: WorkspaceRelativePath = _default_workspace_path,
    config: PyProjectConfig = create_py_project_config(),  # noqa: B008
) -> WorkspaceProject:
    return WorkspaceProject(path=path, config=config)


def create_workspace_root(
    path: FullPath = FIXTURES_ROOT,
    kind: WorkspaceRootKind = WorkspaceRootKind.UV_WORKSPACE,
) -> WorkspaceRoot:
    return WorkspaceRoot(path=path, kind=kind)


def build_workspace_context(
    workspace_root: WorkspaceRoot = create_workspace_root(),
    config: PyProjectConfig = create_py_project_config(),
    projects: tuple[WorkspaceProject, ...] = (create_workspace_project(),),
) -> WorkspaceContext:
    return WorkspaceContext(
        workspace_root=workspace_root, config=config, projects=projects
    )


def _create_context() -> ProjectContext:
    return initialize_project_context(
        project_root=FIXTURES_ROOT, source_root=ProjectRelativePath(Path("src"))
    ).unwrap()


def create_monorepo_context() -> ProjectContext:
    return initialize_project_context(
        project_root=MONOREPO_FIXTURES_ROOT / "packages" / "project_a",
        source_root=ProjectRelativePath(Path("src")),
    ).unwrap()


def build_file_added(current: FileSnapshot) -> FileAdded:
    return FileAdded(
        project_relative_path=current.project_relative_path, current=current
    )


def build_file_updated(current: FileSnapshot, previous: FileSnapshot) -> FileUpdated:
    return FileUpdated(
        project_relative_path=current.project_relative_path,
        current=current,
        previous=previous,
    )


def build_file_deleted(previous: FileSnapshot) -> FileDeleted:
    return FileDeleted(
        project_relative_path=previous.project_relative_path, previous=previous
    )


def create_analyze_project_change(
    current_snapshot: ProjectSnapshot,
    project_id: str = "ABC",
    snapshot_path: FullPath = FullPath(Path("/tmp")),  # noqa: B008
    previous_snapshot: ProjectSnapshot | None = None,
    diff: tuple[FileChange, ...] = tuple(),
) -> AnalyzeProjectChangesResult:
    return AnalyzeProjectChangesResult(
        project_id=project_id,
        snapshot_path=snapshot_path,
        previous_snapshot=previous_snapshot,
        current_snapshot=current_snapshot,
        diff=diff,
    )


def create_analysis_error(
    message: str = "test error",
    file_path: PythonPath | FullPath = PythonPath("test"),
    phase: AnalysisPhase = "project-load",
    details: Mapping[str, object] | None = None,
) -> AnalysisError:
    return AnalysisError(
        message=message, file_path=file_path, phase=phase, details=details
    )


def create_resolve_error(
    message: str = "test error",
    reference: str | Path = "test",
    details: Mapping[str, object] | None = None,
) -> ResolveError:
    return ResolveError(
        message=message,
        reference=reference,
        details=details,
    )


def assert_class_type(class_analysis: ClassAnalysis) -> None:
    for base in class_analysis.bases:
        assert_type_analysis(base, class_analysis.name)
    for variable in class_analysis.variables:
        assert_type_analysis(variable.type, class_analysis.name)
    for method in class_analysis.methods:
        assert_type_analysis(method.return_type, class_analysis.name)
        for parameter in method.parameters:
            assert_type_analysis(parameter.type, class_analysis.name)


def assert_function_type(function: FunctionAnalysis) -> None:
    assert_type_analysis(function.return_type)
    for parameter in function.parameters:
        assert_type_analysis(parameter.type)


def assert_variable_type(variable: VariableAnalysis) -> None:
    assert_type_analysis(variable.type)


@dataclass(frozen=True)
class SimpleResolvedSymbol:
    symbol_id: str
    module_name: str


def build_simple_resolved_symbol(
    symbol_id: str = "parameter", module_name: str = "module"
) -> SimpleResolvedSymbol:
    return SimpleResolvedSymbol(symbol_id=symbol_id, module_name=module_name)


type SimpleResolvedType = (
    PrimitiveType | LiteralValueType | SimpleResolvedSymbol | PackageType
)


def create_package_type(
    symbol_id: SymbolId = SymbolId("package:Package"),
) -> PackageType:
    return PackageType(
        symbol_id=symbol_id,
    )


def create_primitive_type(
    primitive_type: str = "str", parameter_name: str = "parameter"
) -> PrimitiveType:
    return PrimitiveType(primitive_type=primitive_type, parameter_name=parameter_name)


def create_symbol_type(
    symbol: SymbolAnalysis = create_class_analysis(),
    context: FileAnalysisContext = create_file_analysis_context(),
) -> SymbolType:
    return SymbolType(symbol=symbol, context=context)


def create_literal_value_type(
    value: str | bytes | bool | int | float | complex = "test",
    parameter_name: str = "parameter",
) -> LiteralValueType:
    return LiteralValueType(value=value, parameter_name=parameter_name)


def assert_resolved_type_included(
    default: SimpleResolvedType,
    defaults: tuple[ResolvedType, ...],
) -> None:
    if isinstance(default, PrimitiveType):
        target_primitive = next(
            (
                resolve
                for resolve in defaults
                if isinstance(resolve, PrimitiveType)
                and resolve.parameter_name == default.parameter_name
                and resolve.primitive_type == default.primitive_type
            ),
            None,
        )
        if target_primitive is None:
            print(format_object(defaults))
            assert target_primitive is not None

    elif isinstance(default, SimpleResolvedSymbol):
        target_symbol = next(
            (
                resolve
                for resolve in defaults
                if isinstance(resolve, SymbolType)
                and str(resolve.symbol.identity.symbol_id) == default.symbol_id
                and str(resolve.context.analysis.module_name) == default.module_name
            ),
            None,
        )
        if target_symbol is None:
            print(format_object(defaults, depth=4))
            assert target_symbol is not None

    elif isinstance(default, LiteralValueType):
        target_literal = next(
            (
                resolve
                for resolve in defaults
                if isinstance(resolve, LiteralValueType)
                and resolve.parameter_name == default.parameter_name
                and resolve.value == default.value
            ),
            None,
        )
        if target_literal is None:
            print(format_object(defaults, depth=4))
            assert target_literal is not None
    elif isinstance(default, PackageType):
        target_package = next(
            (
                resolve
                for resolve in defaults
                if isinstance(resolve, PackageType)
                and resolve.symbol_id == default.symbol_id
            ),
            None,
        )
        if target_package is None:
            print(format_object(defaults, depth=4))
            assert target_package is not None
    else:
        assert_never(default)


def assert_type_default(
    type_analysis: TypeAnalysis,
    parameter_name: str,
    module: ModuleAnalysis,
    workspace_context: WorkspaceContext,
    defaults: list[SimpleResolvedType],
    class_name: str | None = None,
) -> None:
    resolve_result = resolve_type_analysis(
        type_analysis=type_analysis,
        parameter_name=parameter_name,
        module=module,
        workspace_context=workspace_context,
        class_name=class_name,
    )
    assert isinstance(resolve_result, Success)

    resolves = resolve_result.unwrap()
    # print(format_object(resolves, depth=5))
    if len(defaults) != len(resolves):
        print(format_object(resolves, depth=5))
    assert len(defaults) == len(resolves)
    for default in defaults:
        assert_resolved_type_included(default, resolves)


def assert_type_analysis(
    type_analysis: TypeAnalysis | None, class_name: str | None = None
) -> None:
    if type_analysis is None:
        return
    generated = dump_type(type_analysis=type_analysis, class_name=class_name)
    if type_analysis.text != generated:
        print(f"generated:{generated}")
        print(f"original:{type_analysis.text}")
    original = (
        type_analysis.text.replace("'", '"')
        if class_name is None
        else type_analysis.text.replace("'", '"').replace("Self", class_name)
    )
    assert original == generated


def create_mypy_check_config(
    targets: tuple[Path, ...] = (Path("test.py"),),
    config_file: Path = Path("./pyproject.toml"),
    cache_dir: Path | None = None,
    explicit_package_bases: bool = True,
    mypy_path: tuple[Path, ...] | None = None,
    working_directory: Path = Path.cwd(),
    target: MypyTarget | None = None,
) -> MypyCheckConfig:
    return MypyCheckConfig(
        targets=targets,
        config_file=config_file,
        cache_dir=cache_dir,
        explicit_package_bases=explicit_package_bases,
        mypy_path=mypy_path,
        working_directory=working_directory,
        target=target,
    )


def create_mypy_check_result(
    name: str = "",
    diagnostics: tuple[str, ...] = (),
    details: Mapping[str, object] | None = None,
    skipped_reason: str | None = None,
) -> MypyCheckResult:
    return MypyCheckResult(
        name=name,
        diagnostics=diagnostics,
        details=details,
        skipped_reason=skipped_reason,
    )


def create_mypy_check_execution_error(
    message: str = "test",
    command: list[str] = [],
    env: dict[str, str] | None = None,
    details: Mapping[str, object] | None = None,
) -> MypyCheckExecutionError:
    return MypyCheckExecutionError(
        message=message, command=command, env=env, details=details
    )


def create_ruff_check_result(
    name: str = "",
    diagnostics: tuple[str, ...] = (),
    details: Mapping[str, object] | None = None,
    skipped_reason: str | None = None,
) -> RuffCheckResult:
    return RuffCheckResult(
        name=name,
        diagnostics=diagnostics,
        details=details,
        skipped_reason=skipped_reason,
    )


@dataclass
class BaseContext:
    project: ProjectContext
    source: SourceFileContext
    workspace_context: WorkspaceContext


class AnalysisTestBase:
    def _analyze_module_base(self, file_name: PythonPath) -> ModuleAnalysis:
        context = self._read_module_fixture(file_name)
        result = load_module_analysis(context.project, file_name)
        if isinstance(result, Failure):
            raise result.failure()

        return result.unwrap()[0]

    def _analyze_typealias_bases(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> TypeAliasAnalysis:
        symbol, source_lines, source, _ = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, TypeAlias)
        return analyze_type_alias(
            alias=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
        )

    def _analyze_function_base(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> FunctionAnalysis:
        symbol, source_lines, target_ast, _ = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, Function)
        assert symbol.lineno
        # print(index.keys())
        # print(symbol.name)
        # print(repr(ast_symbol))
        assert isinstance(target_ast, ast.FunctionDef | ast.AsyncFunctionDef)
        return analyze_function(
            func=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
            ast_func=target_ast,
        )

    def _analyze_variable_base(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> tuple[VariableAnalysis, BaseContext, FileAnalysisContext]:
        # symbol, source_lines, target_ast, imported = self._analyze_symbol(
        #     file_name, symbol_name, dump_required
        # )
        # assert isinstance(symbol, Attribute)
        # return analyze_variable(
        #     variable=symbol,
        #     name=symbol_name,
        #     context=initialize_symbol_context(
        #         module_name=file_name, name=symbol_name, source_lines=source_lines
        #     ),
        #     ast_symbol=target_ast,
        #     imported=imported,
        # ), base_context
        file_analysis_context, base_context = self._analyze_file_full(
            file_name=file_name
        )
        target_identity = build_declaration_identity(
            module_path=file_name, symbol_name=symbol_name
        )
        symbol = file_analysis_context.metadata.symbols.get(target_identity)
        assert isinstance(symbol, VariableAnalysis)
        return symbol, base_context, file_analysis_context

    def _analyze_class_base(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> ClassAnalysis:
        symbol, source_lines, target_ast, imported = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, Class)
        assert symbol.lineno
        assert isinstance(target_ast, ast.ClassDef)
        return analyze_class(
            cls=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
            ast=target_ast,
            imported=imported,
        )

    def _analyze_file_full(
        self, file_name: PythonPath
    ) -> tuple[FileAnalysisContext, BaseContext]:
        module_name = file_name
        context = self._read_module_fixture(module_name)
        analysis_result = load_file_analysis_context(
            context=context.project,
            file_path=context.project.source_root / context.source.path,
            option=AnalysisOption(no_check_cache=True),
        )
        assert isinstance(analysis_result, Success)
        analysis_context = analysis_result.unwrap()
        return analysis_context, context

    def _analyze_symbol(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> tuple[
        SymbolAnalysis,
        list[str],
        AstTargetSymbolType | None,
        tuple[ImportAnalysis, ...],
    ]:
        module_name = file_name
        context = self._read_module_fixture(module_name)

        module = context.source.module
        symbol = module[symbol_name]

        if dump_required:
            logger.info(symbol.as_dict())

        source_full_path = (
            context.project.project_root
            / context.project.source_root
            / context.source.path
        )
        source = source_full_path.read_text(
            encoding="utf-8",
        )
        source_lines = source.splitlines(keepends=True)

        index = None
        ast = get_ast_index(index, source, module_name)
        target_ast = None
        for key in ast:
            if key.name == symbol_name:
                target_ast = ast[key]

        imported = _extract_imports(
            module=module, source=source, source_lines=source_lines
        )

        return symbol, source_lines, target_ast, tuple(imported)

    _default_index: dict[str, AstTargetSymbolType] = {}

    def _build_class_function_index(
        self,
        tree: ast.Module | ast.ClassDef,
        index: dict[str, AstTargetSymbolType] = _default_index,
    ) -> dict[str, AstTargetSymbolType]:

        for child in ast.iter_child_nodes(tree):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                key = child.name
                index[key] = child
            if isinstance(child, ast.Assign):  # noqa: SIM102
                if child.end_lineno is not None:
                    for target in child.targets:
                        if isinstance(target, ast.Name):
                            key = target.id
                            index[key] = child
            if isinstance(child, ast.AnnAssign):  # noqa: SIM102
                if child.end_lineno is not None:  # noqa: SIM102
                    if isinstance(child.target, ast.Name):
                        key = child.target.id
                        index[key] = child
            if isinstance(child, ast.ClassDef):
                self._build_class_function_index(child, index)
        return index

    def _read_module_fixture(self, module_path: PythonPath) -> BaseContext:
        context = _create_context()
        # search_path = context.project_root / context.source_root
        # print("search:", search_path)
        # print("modulePath:", modulePath)

        # loader = GriffeLoader(
        #     search_paths=[search_path],
        # )
        # module = loader.load(modulePath)
        # if isinstance(module, Module):
        #     print("location:", module.filepath)
        #     return module
        # raise ValueError("Invalid:")
        result = load_module(context, module_path)

        source_file_context = result.unwrap()

        workspace_result = initialize_workspace_context(
            root=WorkspaceRoot(
                path=FIXTURES_ROOT, kind=WorkspaceRootKind.STANDALONE_PROJECT
            )
        )

        assert isinstance(result, Success)

        workspace_context = workspace_result.unwrap()

        return BaseContext(
            project=context,
            source=source_file_context,
            workspace_context=workspace_context,
        )


def create_project_snapshot_workspace(
    project_id: str = "test",
    snapshot_root_path: FullPath = FullPath(Path("src")),
    snapshot_path: FullPath = FullPath(Path("src")),
) -> ProjectSnapshotWorkspace:
    return ProjectSnapshotWorkspace(
        project_id=project_id,
        snapshot_root_path=snapshot_root_path,
        snapshot_path=snapshot_path,
    )


def create_analyze_project_changes_result(
    project_id: str = "test",
    snapshot_path: FullPath = FullPath(Path("src")),
    previous_snapshot: ProjectSnapshot | None = None,
    current_snapshot: ProjectSnapshot = create_project_snapshot(),
    diff: tuple[FileChange, ...] = (),
) -> AnalyzeProjectChangesResult:
    return AnalyzeProjectChangesResult(
        project_id=project_id,
        snapshot_path=snapshot_path,
        previous_snapshot=previous_snapshot,
        current_snapshot=current_snapshot,
        diff=diff,
    )


def create_symbol_extract_context(
    imported: tuple[ImportAnalysis, ...] = (),
    symbols: tuple[SymbolAnalysis, ...] = (),
) -> SymbolExtractContext:
    return SymbolExtractContext(
        imported=imported,
        symbols=symbols,
    )


def create_tool_config_error(
    message: str = "test",
    details: Mapping[str, object] | None = None,
) -> ToolConfigError:
    return ToolConfigError(
        message=message,
        details=details,
    )


def create_ruff_check_execution_error(
    message: str = "test",
    command: list[str] = ["test"],
    details: Mapping[str, object] | None = None,
) -> RuffCheckExecutionError:
    return RuffCheckExecutionError(
        message=message,
        command=command,
        details=details,
    )


def create_resolved_reference(
    import_analysis: ImportAnalysis | None = None,
    module_path: PythonPath = PythonPath("test::Test"),
    symbol_id: SymbolId | None = None,
) -> ResolvedReference:
    return ResolvedReference(
        import_analysis=import_analysis,
        module_path=module_path,
        symbol_id=symbol_id,
    )


def create_resolved_class(
    symbol: ClassAnalysis = create_class_analysis(),
    module: ModuleAnalysis = create_module_analysis(),
) -> ResolvedClass:
    return ResolvedClass(
        symbol=symbol,
        module=module,
    )


def create_external_class(
    reference: ResolvedReference = create_resolved_reference(),
) -> ExternalClass:
    return ExternalClass(
        reference=reference,
    )


def create_unresolved_class(
    reference_name: str = "test",
    reason: UnresolvedClassReason = "reference-not-resolved",
) -> UnresolvedClass:
    return UnresolvedClass(
        reference_name=reference_name,
        reason=reason,
    )


def create_class_resolution_collection(
    _collection: tuple[ClassResolution, ...] = (),
) -> ClassResolutionCollection:
    return ClassResolutionCollection(
        _collection=_collection,
    )


def create_mypy_check_results(
    src: MypyCheckResult = create_mypy_check_result(),
    test_support: MypyCheckResult = create_mypy_check_result(),
    tests: MypyCheckResult = create_mypy_check_result(),
) -> MypyCheckResults:
    return MypyCheckResults(
        src=src,
        test_support=test_support,
        tests=tests,
    )


def create_mypy_check_report(
    results: MypyCheckResults = create_mypy_check_results(),
) -> MypyCheckReport:
    return MypyCheckReport(
        results=results,
    )


def create_ruff_check_config(
    target: Path = Path("src"),
    working_directory: Path = Path("src"),
) -> RuffCheckConfig:
    return RuffCheckConfig(
        target=target,
        working_directory=working_directory,
    )


def create_dependency_information(
    source: DeclarationIdentity = create_declaration_identity(),
    target_name: str = "test",
) -> DependencyInformation:
    return DependencyInformation(
        source=source,
        target_name=target_name,
    )


def create_symbol_context(
    dependencies: list[DependencyInformation] = [create_dependency_information()],
    declaration: DeclarationIdentity = create_declaration_identity(),
    source_lines: list[str] = ["test"],
    line_start_offsets: list[int] = [1],
) -> SymbolContext:
    return SymbolContext(
        dependencies=dependencies,
        declaration=declaration,
        source_lines=source_lines,
        line_start_offsets=line_start_offsets,
    )


def create_ast_class_function_key(
    name: str = "test",
    end_line: int = 1,
) -> AstClassFunctionKey:
    return AstClassFunctionKey(
        name=name,
        end_line=end_line,
    )


def create_ast_import_key(
    line_no: int = 1,
) -> AstImportKey:
    return AstImportKey(
        line_no=line_no,
    )


def create_file_symbol_index(
    file_path: ProjectRelativePath = ProjectRelativePath(Path("src/package/user.py")),
    file_size: int = 1,
    modified_time_ns: int = 1,
    symbol_names: tuple[str, ...] = (),
) -> FileSymbolIndex:
    return FileSymbolIndex(
        file_path=file_path,
        file_size=file_size,
        modified_time_ns=modified_time_ns,
        symbol_names=symbol_names,
    )


def create_project_symbol_cache(
    project_context: ProjectContext = build_project_context(),
    _cache: dict[ProjectRelativePath, tuple[str, ...]] = {},
) -> ProjectSymbolCache:
    return ProjectSymbolCache(
        project_context=project_context,
        _cache=_cache,
    )
