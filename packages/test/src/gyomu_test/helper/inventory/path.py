from pathlib import Path

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_schema.schemas.python.types import PythonPath
from gyomu_schema.schemas.types import FullPath


def get_default_config_path(
    python_path: PythonPath, project_context: ProjectContext
) -> FullPath:
    """Get the default configuration file path for a given Python path and project
    context.

    Constructs and returns the full file path for a default configuration file based on
    the given Python module path and project context.

    Args:
        python_path (PythonPath): The Python module path string to be converted into a
            relative configuration file path.
        project_context (ProjectContext): The project context containing the root
            directory path.

    Returns:
        FullPath: The full path to the default configuration file.
    """

    relative_path = Path(python_path.replace(".", "/") + ".default.json")
    return FullPath(project_context.project_root / ".gyomu" / "config" / relative_path)
