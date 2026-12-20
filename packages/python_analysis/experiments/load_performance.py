
from os import getcwd
from pathlib import Path

from gyomu_infra.logger import logger
from gyomu_python_analysis.analysis.initialize import initialize_project_context
from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.analysis.workspace import find_root
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure, Success
from time import perf_counter

def test()->None:
    current_path = FullPath(Path(getcwd()))
    workspace_result = find_root(current_path)
    if isinstance(workspace_result, Failure):
        logger.error_object(workspace_result.failure())
        return
    workspace_context = workspace_result.unwrap()

    monorepo_root = workspace_context.root_project_context

    normal_project = workspace_context.get_project_context("gyomu-infra")
    assert normal_project

    root_project = initialize_project_context(project_root=normal_project.project_root,source_root=ProjectRelativePath(Path(""))).unwrap()
    tests_project = initialize_project_context(project_root=normal_project.project_root,source_root=ProjectRelativePath(Path("tests"))).unwrap()

    test_path = ProjectRelativePath(Path("packages/infra/tests/unit/gyomu/date/test_business_calendar.py"))
    started_at = perf_counter()

    test_file_analysis_result = load_file_analysis_context(
                context=monorepo_root,
                file_path=test_path,
            )
    elapsed = perf_counter() - started_at
    assert isinstance(test_file_analysis_result,Success)

    logger.info(f"time: {elapsed}s")

    started_at = perf_counter()
    test_path = ProjectRelativePath(Path("tests/unit/gyomu/date/test_business_calendar.py"))
    test_file_analysis_result = load_file_analysis_context(
                context=root_project,
                file_path=test_path,
            )
    elapsed = perf_counter() - started_at
    assert isinstance(test_file_analysis_result,Success)

    logger.info(f"time: {elapsed}s")

if __name__ == "__main__":
    test()
