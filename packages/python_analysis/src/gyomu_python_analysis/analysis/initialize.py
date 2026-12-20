import ast
from pathlib import Path
from tomllib import loads
from typing import Any

from gyomu_infra.filesystem.file_io import enumerate_files, read_text
from gyomu_schema.schemas.python.types import (
    ProjectRelativePath,
    PythonPath,
    WorkspaceRelativePath,
)
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure, Result, Success

from gyomu_python_analysis.error.analysis import AnalysisError
from gyomu_python_analysis.project.context import (
    PackageRoot,
    ProjectContext,
    PyProjectConfig,
    WorkspaceProject,
)


def resolve_source_root(project_root: FullPath) -> ProjectRelativePath:
    """Resolve the source root directory for a given project root."""

    if (project_root / "src").is_dir():
        return ProjectRelativePath(Path("src"))

    return ProjectRelativePath(Path("."))


def _internal_initialize_project(
    config: PyProjectConfig, project_root: FullPath, source_root: ProjectRelativePath
) -> ProjectContext:
    """Initialize a project context from workspace and project configurations."""

    files = find_included_python_files(
        project_root=project_root, source_root=source_root
    )
    package_roots = find_package_roots(
        project_root=project_root,
        source_root=source_root,
    )
    return ProjectContext(
        project_root=project_root,
        source_root=source_root,
        config=config,
        included_files=files,
        package_roots=package_roots,
    )


def initialize_project_from_workspace(
    workspace_path: FullPath, project: WorkspaceProject
) -> ProjectContext:
    """Initialize a project context from workspace and project configurations."""

    project_root, source_root = _initialize_project_root_source_root(
        workspace_path=workspace_path, project=project
    )
    return _internal_initialize_project(
        config=project.config, project_root=project_root, source_root=source_root
    )


def initialize_project_root_context_from_workspace(
    workspace_path: FullPath, project: WorkspaceProject
) -> ProjectContext:
    """Initialize a project context from workspace and project configurations."""

    project_root, _ = _initialize_project_root_source_root(
        workspace_path=workspace_path, project=project
    )
    source_root = ProjectRelativePath(Path(""))
    return _internal_initialize_project(
        config=project.config, project_root=project_root, source_root=source_root
    )


def get_project_root_context(project_context: ProjectContext) -> ProjectContext:
    return _internal_initialize_project(
        config=project_context.config,
        project_root=project_context.project_root,
        source_root=ProjectRelativePath(Path("")),
    )


def initialize_project_context(
    project_root: FullPath, source_root: ProjectRelativePath
) -> Result[ProjectContext, AnalysisError]:
    """Initialize the project context from the given project root and source root."""

    pyproject_path = project_root / "pyproject.toml"
    read_result = read_text(pyproject_path)
    if isinstance(read_result, Failure):
        return Failure(
            AnalysisError(
                "fail to read pyproject.toml",
                file_path=PythonPath(""),
                phase="project-load",
            ).chain(read_result.failure())
        )
    toml_data = loads(read_result.unwrap())
    # print(repr(toml_data))
    config_result = analyze_project_config(
        project_root=project_root, toml_data=toml_data
    )
    if isinstance(config_result, Failure):
        return config_result

    return Success(
        _internal_initialize_project(
            config=config_result.unwrap(),
            project_root=project_root,
            source_root=source_root,
        )
    )


def _initialize_project_root_source_root(
    workspace_path: FullPath, project: WorkspaceProject
) -> tuple[FullPath, ProjectRelativePath]:
    """Initialize project root and source root from workspace path and project
    configuration.

    Initialize project root and source root from workspace path and project
    configuration.
    """
    project_root = FullPath(workspace_path / project.path)
    source_root = resolve_source_root(project_root)
    return (project_root, source_root)


def find_package_roots_from_workspace_project(
    workspace_path: FullPath, project: WorkspaceProject
) -> tuple[PackageRoot, ...]:
    """Find package root directories from workspace project configuration.

    Find package root directories from workspace project configuration.
    """
    project_root, source_root = _initialize_project_root_source_root(
        workspace_path=workspace_path, project=project
    )
    return find_package_roots(project_root=project_root, source_root=source_root)


def find_package_roots(
    project_root: FullPath,
    source_root: ProjectRelativePath,
) -> tuple[PackageRoot, ...]:
    """Find package root directories within the source root.

    Find all package root directories containing an `__init__.py` file within the source
    root.
    """
    source_path = project_root / source_root

    return tuple(
        PackageRoot(
            path=ProjectRelativePath(path.relative_to(project_root)),
            module_name=path.name,
        )
        for path in sorted(source_path.iterdir(), key=lambda path: path.name)
        if path.is_dir() and (path / "__init__.py").is_file()
    )


def find_included_python_files(
    project_root: FullPath, source_root: ProjectRelativePath
) -> frozenset[ProjectRelativePath]:
    """Find all included Python source files within the project."""

    source_path = project_root / source_root
    files = enumerate_files(source_path, _is_python_source_file, project_root)
    return frozenset(ProjectRelativePath(path) for path in files)


def _is_python_source_file(path: Path) -> bool:
    """Check if the given path is a non-test Python source file."""

    return path.suffix == ".py" and not _is_test_file(path)


def _is_test_file(path: Path) -> bool:
    """Check if the given path corresponds to a test file."""

    return path.name.startswith("test_") or path.name.endswith("_test.py")


def analyze_project_config(
    project_root: FullPath,
    toml_data: dict[str, Any],
    project_relative_path: WorkspaceRelativePath | None = None,
    workspace_config: PyProjectConfig | None = None,
) -> Result[PyProjectConfig, AnalysisError]:
    """Analyze the project configuration from parsed pyproject.toml data."""

    if project_relative_path is None:
        project_relative_path = WorkspaceRelativePath(Path("."))
    project = toml_data.get("project", {})
    name = project.get("name", "")
    description = project.get("description", None)
    is_version_dynamic = "dynamic" in project and "version" in project["dynamic"]
    version = project.get("version", "")
    # print(version)
    # print(is_version_dynamic)
    if is_version_dynamic:
        backend = toml_data["build-system"]["requires"]
        # print(backend)
        if "hatchling" in backend:
            version_path = (
                None
                if "tool" not in toml_data
                else toml_data["tool"]["hatch"]["version"]["path"]
            )
            # print(version_path)
            if isinstance(version_path, str):
                version_result = read_version(project_root / Path(version_path))
                if isinstance(version_result, Failure):
                    return version_result
                version = version_result.unwrap()

    formatter_line_length: int | None = None
    tool = toml_data.get("tool")
    if (
        isinstance(tool, dict)
        and isinstance(tool.get("ruff"), dict)
        and "line-length" in tool["ruff"]
    ):
        formatter_line_length = int(tool["ruff"]["line-length"])
    if formatter_line_length is None:
        formatter_line_length = (
            workspace_config.formatter_line_length
            if workspace_config is not None
            else 88
        )
    return Success(
        PyProjectConfig(
            name=name,
            description=description,
            version=str(version),
            formatter_line_length=formatter_line_length,
            path=project_relative_path,
            _toml_data=toml_data,
        )
    )


def read_version(path: Path) -> Result[str | None, AnalysisError]:
    """Read the project version from a source file using AST parsing."""

    # print(path)
    source_result = read_text(path)
    if isinstance(source_result, Failure):
        return Failure(
            AnalysisError(
                "fail to read version file",
                file_path=PythonPath(""),
                phase="project-load",
                details={"path": path},
            )
        )
    tree = ast.parse(source_result.unwrap(), filename=str(path))

    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "__version__"
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            return Success(node.value.value)

    return Success(None)


# if __name__ == "__main__":
#     result = initialize_project_context(
#         project_root=FullPath(
#             Path("c:/data/program/python/gyomu-python/packages/docstring")
#         ),
#         source_root=ProjectRelativePath(Path("./src")),
#     )
#     if isinstance(result, Success):
#         print("Success")
#     else:
#         print(repr(result.failure()))
