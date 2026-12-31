import gc
import tracemalloc
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from time import perf_counter

from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SymbolId,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_schema.utility.fromatting import format_object
from pydantic import BaseModel
from returns.result import Failure, Result, Success

from gyomu_python_analysis.analysis.initialize import initialize_project_from_workspace
from gyomu_python_analysis.analysis.load_file_context import (
    load_file_analysis_context,
    load_file_analysis_context_and_index,
)
from gyomu_python_analysis.analysis.symbol_index import load_symbol_index
from gyomu_python_analysis.error.analysis import AnalysisError
from gyomu_python_analysis.path.conversion import (
    python_path_to_source_project_relative_path,
)
from gyomu_python_analysis.project.context import (
    ProjectContext,
    PyProjectConfig,
    WorkspaceProject,
)


def get_rss_bytes() -> int | None:
    status_path = Path("/proc/self/status")

    if not status_path.exists():
        return None

    for line in status_path.read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) * 1024

    return None


class FileSymbolIndex(BaseModel):
    file_path: ProjectRelativePath
    file_size: int
    modified_time_ns: int
    symbol_names: tuple[str, ...]


# def load_file_symbols(project_context: ProjectContext, file_path:ProjectRelativePath,)


@dataclass(frozen=True)
class ProjectSymbolCache:
    project_context: ProjectContext
    _cache: dict[ProjectRelativePath, tuple[str, ...]]

    def find_files(self, symbol_name: str) -> tuple[ProjectRelativePath, ...]:
        return tuple(
            file_path
            for file_path in self._cache
            if symbol_name in self._cache[file_path]
        )

    def get_symbol_names(self, file_path: ProjectRelativePath) -> tuple[str, ...]:
        return self._cache[file_path]

    def _register_symbol_names(
        self, file_path: ProjectRelativePath, symbol_names: tuple[str, ...]
    ) -> None:
        self._cache[file_path] = symbol_names


class _FileAnalysisCache:
    def __init__(self) -> None:
        self._cache: dict[PythonPath, FileAnalysisContext] = {}

    def get_file_analysis_context(
        self,
        project_context: ProjectContext,
        identity: DeclarationIdentity,
    ) -> Result[FileAnalysisContext, AnalysisError]:
        python_path = identity.get_module_name()
        context = self._cache.get(python_path)
        if context is not None:
            return Success(context)
        file_path = python_path_to_source_project_relative_path(
            path=python_path, context=project_context
        )
        return self.get_file_analysis_context_by_path(
            project_context=project_context, file_path=file_path
        )

    def get_file_analysis_context_by_path(
        self, project_context: ProjectContext, file_path: ProjectRelativePath
    ) -> Result[FileAnalysisContext, AnalysisError]:
        context_result = load_file_analysis_context(
            context=project_context,
            file_path=file_path,
        )
        if isinstance(context_result, Failure):
            return context_result
        file_context = context_result.unwrap()

        return Success(
            self._cache.setdefault(file_context.analysis.module_name, file_context)
        )

    def invalidate_file_analysis(
        self,
        module_path: PythonPath,
    ) -> None:
        self._cache.pop(module_path, None)


class WorkspaceRootKind(Enum):
    """Defines the kind of workspace root, such as a uv workspace or a standalone
    project.
    """

    UV_WORKSPACE = "uv-workspace"
    """Represents a uv-managed workspace root."""

    STANDALONE_PROJECT = "standalone-project"
    """Represents a standalone project root."""


@dataclass(frozen=True)
class WorkspaceRoot:
    """Represents the root directory of a workspace, including its path and root
    kind.
    """

    path: FullPath
    """The full path of the workspace root."""

    kind: WorkspaceRootKind
    """The kind of workspace root."""


class WorkspaceContext:
    """Encapsulates workspace context, containing the workspace configuration and its
    projects.
    """

    root_project_context: ProjectContext
    workspace_root: WorkspaceRoot
    config: PyProjectConfig
    projects: tuple[WorkspaceProject, ...]
    _project_indexes: dict[str, ProjectContext]
    _project_contexts: dict[str, ProjectContext]
    _file_analysis_cache: _FileAnalysisCache

    def __init__(
        self,
        workspace_root: WorkspaceRoot,
        config: PyProjectConfig,
        projects: tuple[WorkspaceProject, ...],
    ) -> None:
        self.workspace_root = workspace_root
        self.config = config
        self.projects = projects
        self._project_indexes: dict[str, ProjectContext] = {}
        self._project_contexts: dict[str, ProjectContext] = {}
        self._file_analysis_cache = _FileAnalysisCache()
        self.root_project_context = ProjectContext(
            project_root=workspace_root.path,
            source_root=ProjectRelativePath(Path(".")),
            config=config,
        )

    def _initialize_project_indexes(self) -> None:
        for project in self.projects:
            project_context = initialize_project_from_workspace(
                self.workspace_root.path, project
            )
            self._project_contexts[project.config.name] = project_context
            for package_root in project_context.package_roots:
                self._project_indexes[package_root.module_name] = project_context

    def get_project_context(self, package_name: str) -> ProjectContext | None:
        if len(self._project_contexts) == 0:
            self._initialize_project_indexes()
        return self._project_contexts.get(package_name)

    def find_file_analysis_context_by_module_path(
        self, module_path: PythonPath
    ) -> Result[tuple[FileAnalysisContext, ProjectContext] | None, AnalysisError]:
        """Find analysis context for a module in a workspace-managed package.

        Gyomu Context: Returns Success(None) when the module's root package is not
        managed by the workspace. Returns Failure when the package is managed but
        the target module does not exist or cannot be analyzed.
        """
        return self.find_file_analysis_context(
            DeclarationIdentity.create_from_symbol_id(
                symbol_id=SymbolId(f"{module_path}::Test")
            )
        )

    def find_file_analysis_context(
        self,
        target_identity: DeclarationIdentity,
    ) -> Result[tuple[FileAnalysisContext, ProjectContext] | None, AnalysisError]:
        """Find analysis context for a module in a workspace-managed package.

        Gyomu Context: Returns Success(None) when the module's root package is not
        managed by the workspace. Returns Failure when the package is managed but
        the target module does not exist or cannot be analyzed.
        """
        module_path = target_identity.get_module_name()
        if len(self._project_indexes) == 0:
            self._initialize_project_indexes()
        root_module_name = module_path.split(".")[0]
        target_package = self._project_indexes.get(root_module_name)
        if target_package is None:
            return Success(None)
        else:
            project_source_path = python_path_to_source_project_relative_path(
                path=module_path, context=target_package
            )
            if not (target_package.project_root / project_source_path).exists():
                return Failure(
                    AnalysisError(
                        message="target module not found",
                        file_path=module_path,
                        phase="workspace-discovery",
                        details={"project_name": target_package.config.name},
                    )
                )
            return self._file_analysis_cache.get_file_analysis_context(
                target_package, target_identity
            ).bind(lambda file: Success((file, target_package)))

    def invalidate_file_analysis(
        self,
        module_path: PythonPath,
    ) -> None:
        self._file_analysis_cache.invalidate_file_analysis(module_path)

    def get_project_symbol_index(
        self,
        project_context: ProjectContext | None,
    ) -> Result[tuple[ProjectSymbolCache, ...], AnalysisError | ValidationError]:
        if project_context is not None:
            target_project = self.get_project_context(project_context.config.name)
            if target_project is None:
                return Failure(
                    ValidationError(
                        "project is invalid",
                        location=(project_context.config.name,),
                        input=project_context,
                    )
                )
            return load_project_symbol_indexes(project_context=project_context).map(
                lambda cache: (cache,)
            )
        else:
            if len(self._project_indexes) == 0:
                self._initialize_project_indexes()
            result: list[ProjectSymbolCache] = []
            for project_name in self._project_contexts:
                target_project = self._project_contexts[project_name]

                # initialize
                project_start = perf_counter()
                project_memory_before = tracemalloc.get_traced_memory()[0]
                project_rss_before = get_rss_bytes()
                load_result = load_project_symbol_indexes(
                    project_context=target_project
                )
                if isinstance(load_result, Failure):
                    return load_result
                result.append(load_result.unwrap())
                project_elapsed = perf_counter() - project_start
                project_memory_after, project_peak = tracemalloc.get_traced_memory()
                project_rss_after = get_rss_bytes()
                print("-----")
                print(project_name)
                print(f"Project elapsed: {project_elapsed:.3f} sec")
                print(
                    "Traced memory delta: "
                    f"{
                        (project_memory_after - project_memory_before)
                        / 1024
                        / 1024:.2f} MiB"
                )
                print(f"Traced peak: {project_peak / 1024 / 1024:.2f} MiB")

                if project_rss_before is not None and project_rss_after is not None:
                    print(
                        "RSS delta: "
                        f"{
                            (project_rss_after - project_rss_before)
                            / 1024
                            / 1024:.2f} MiB"
                    )
            return Success(tuple(result))


def load_project_symbol_indexes(
    project_context: ProjectContext,
) -> Result[ProjectSymbolCache, AnalysisError]:
    project_cache = ProjectSymbolCache(_cache={}, project_context=project_context)
    for file in project_context.included_files:
        symbol_result = load_symbol_index(
            context=project_context, source_file_path=file
        )
        if isinstance(symbol_result, Failure):
            load_result = load_file_analysis_context_and_index(
                context=project_context, file_path=file
            )
            if isinstance(load_result, Failure):
                return load_result
            symbol_names = load_result.unwrap()[1].symbol_names
        else:
            symbol_names = symbol_result.unwrap().symbol_names
        project_cache._register_symbol_names(file_path=file, symbol_names=symbol_names)
    return Success(project_cache)


def report_memory(label: str) -> None:
    current, peak = tracemalloc.get_traced_memory()
    print(
        f"{label}: "
        f"current={current / 1024 / 1024:.2f} MiB, "
        f"peak={peak / 1024 / 1024:.2f} MiB"
    )


def test(workspace_context: WorkspaceContext) -> None:
    tracemalloc.start()

    total_start = perf_counter()
    total_memory_before = tracemalloc.get_traced_memory()[0]
    total_rss_before = get_rss_bytes()

    result = workspace_context.get_project_symbol_index(None)
    if isinstance(result, Failure):
        print(format_object(result, depth=5))

    total_elapsed = perf_counter() - total_start
    total_memory_after, total_peak = tracemalloc.get_traced_memory()
    total_rss_after = get_rss_bytes()

    print(f"Total elapsed: {total_elapsed:.3f} sec")
    print(
        "Traced memory delta: "
        f"{(total_memory_after - total_memory_before) / 1024 / 1024:.2f} MiB"
    )
    print(f"Traced peak: {total_peak / 1024 / 1024:.2f} MiB")

    if total_rss_before is not None and total_rss_after is not None:
        print(
            f"RSS delta: {(total_rss_after - total_rss_before) / 1024 / 1024:.2f} MiB"
        )
    report_memory("Before GC")
    collected = gc.collect()

    report_memory("After GC")
    print(f"GC collected objects: {collected}")
    snapshot = tracemalloc.take_snapshot()

    for stat in snapshot.statistics("lineno")[:30]:
        print(stat)
