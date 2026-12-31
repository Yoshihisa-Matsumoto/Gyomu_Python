from os import getcwd
from pathlib import Path

from gyomu_schema.schemas.types import FullPath

from gyomu_python_analysis.analysis.workspace import find_root
from gyomu_python_analysis.project.workspace import test


def start() -> None:
    workspace_context = find_root(FullPath(Path(getcwd()))).unwrap()
    test(workspace_context)


if __name__ == "__main__":
    start()
