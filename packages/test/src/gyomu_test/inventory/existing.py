import re
from pathlib import Path
from typing import Literal

from gyomu_infra.filesystem.file_io import enumerate_files
from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.method_analysis import MethodAnalysis
from gyomu_schema.schemas.python.symbol_base import DeclarationKind
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestItem,
)
from returns.result import Failure, Result, Success

from gyomu_test.error.inventory import FileInventoryError, ProjectInventoryError
from gyomu_test.error.test import GyomuTestError


def _is_test_file(path: Path) -> bool:
    """Check if the given path corresponds to a test file."""

    return (
        path.name.startswith("test_") or path.name.endswith("_test.py")
    ) and path.suffix == ".py"


def _get_expected_source_file_path(
    project_context: ProjectContext, test_file_path: ProjectRelativePath
) -> Result[ProjectRelativePath, GyomuTestError]:
    parts = test_file_path.parts

    if len(parts) < 3 or parts[0] != "tests":
        return Failure(GyomuTestError(f"Invalid test file path: {test_file_path}"))

    test_file_name = parts[-1]
    if test_file_name.startswith("test_"):
        source_file_name = test_file_name[len("test_") :]
    elif test_file_name.endswith("_test.py"):
        source_file_name = test_file_name[: -len("_test.py")] + ".py"
    else:
        return Failure(GyomuTestError(f"Invalid test file name: {test_file_name}"))

    return Success(
        ProjectRelativePath(
            Path(
                project_context.source_root,
                *parts[2:-1],
                source_file_name,
            )
        )
    )


def _get_test_kind(
    test_file_path: ProjectRelativePath,
) -> Literal["unit", "integration"] | None:
    parts = test_file_path.parts

    if len(parts) < 2 or parts[0] != "tests":
        return None

    test_kind = parts[1]
    if test_kind == "unit":
        return "unit"
    if test_kind == "integration":
        return "integration"

    return None


def _get_expected_source_file(
    project_context: ProjectContext, test_file_path: ProjectRelativePath
) -> Result[
    tuple[
        ProjectRelativePath,
        tuple[Literal["unit", "integration"], FileAnalysisContext] | None,
    ],
    GyomuTestError | FileInventoryError,
]:
    expected_source_file_path_result = _get_expected_source_file_path(
        project_context=project_context, test_file_path=test_file_path
    )
    if isinstance(expected_source_file_path_result, Failure):
        return expected_source_file_path_result
    expected_source_file_path = expected_source_file_path_result.unwrap()
    source_file_exists = (
        project_context.project_root / expected_source_file_path
    ).exists()

    if not source_file_exists:
        return Success((expected_source_file_path, None))

    test_kind = _get_test_kind(test_file_path=test_file_path)

    if test_kind is None:
        return Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
            )
        )
    source_file_analysis_result = load_file_analysis_context(
        context=project_context, file_path=expected_source_file_path
    )
    if isinstance(source_file_analysis_result, Failure):
        return source_file_analysis_result.alt(
            lambda error: GyomuTestError("fail to analyze source file").chain(error)
        )
    return Success(
        (expected_source_file_path, (test_kind, source_file_analysis_result.unwrap()))
    )


def _to_snake_case(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return name.lower()


def _find_source_target(
    test_class: ClassAnalysis, source_file_analysis: FileAnalysisContext
) -> ClassAnalysis | FunctionAnalysis | MethodAnalysis | None:
    if not test_class.name.startswith("Test"):
        return None
    target_name = test_class.name[4:]
    if "_" in target_name:
        parts = target_name.split("_")
        if len(parts) > 2:
            return None
        target_class_name = parts[0]
        target_method_name = _to_snake_case(parts[1])
        target_class = next(
            (
                symbol
                for symbol in source_file_analysis.analysis.symbols
                if (
                    symbol.name == target_class_name
                    or symbol.name == "_" + target_class_name
                )
                and symbol.kind == DeclarationKind.CLASS
            ),
            None,
        )
        if target_class is None:
            return None
        target_method = next(
            (
                method
                for method in target_class.methods
                if method.name == target_method_name
                or method.name == "_" + target_method_name
            ),
            None,
        )
        return target_method

    else:
        target_class = next(
            (
                symbol
                for symbol in source_file_analysis.analysis.symbols
                if (symbol.name == target_name or symbol.name == "_" + target_name)
                and symbol.kind == DeclarationKind.CLASS
            ),
            None,
        )
        if target_class is not None:
            return target_class
        target_function_name = _to_snake_case(target_name)
        target_function = next(
            (
                symbol
                for symbol in source_file_analysis.analysis.symbols
                if (
                    symbol.name == target_function_name
                    or symbol.name == "_" + target_function_name
                )
                and symbol.kind == DeclarationKind.FUNCTION
            ),
            None,
        )
        return target_function


def collect_existing_test_inventory(
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
) -> Result[
    tuple[SourceInventory, ...],
    GyomuTestError | ProjectInventoryError,
]:
    tests_path = project_context.project_root / "tests"
    files = enumerate_files(tests_path, _is_test_file)
    error_files: list[FileInventoryError] = []

    inventories: list[SourceInventory] = []
    for file in files:
        test_file_analysis_result = load_file_analysis_context(
            context=workspace_context.root_project_context,
            file_path=ProjectRelativePath(
                file.relative_to(workspace_context.workspace_root.path)
            ),
        )
        if isinstance(test_file_analysis_result, Failure):
            return test_file_analysis_result.alt(
                lambda error: GyomuTestError("fail to analyze test file").chain(error)
            )
        test_file_analysis = test_file_analysis_result.unwrap()
        test_file_path = ProjectRelativePath(
            file.relative_to(project_context.project_root)
        )
        expected_source_file_result = _get_expected_source_file(
            project_context=project_context, test_file_path=test_file_path
        )
        if isinstance(expected_source_file_result, Failure):
            failure = expected_source_file_result.failure()
            if isinstance(failure, GyomuTestError):
                return Failure(failure)
            else:
                error_files.append(failure)
                continue

        expected_source_file_path, source_file_exists = (
            expected_source_file_result.unwrap()
        )

        test_kind = (
            source_file_exists[0] if source_file_exists is not None else "out-of-scope"
        )

        unknown_root_cases: list[TestCase] = []
        unknown_root_items: list[TestItem] = []
        items: list[SourceInventoryItem] = []
        for symbol in test_file_analysis.analysis.symbols:
            if isinstance(symbol, FunctionAnalysis):
                if symbol.name.startswith("test_"):
                    # -> to unknown cases
                    unknown_root_cases.append(
                        TestCase(test_case_identity=symbol.identity)
                    )

            elif isinstance(symbol, ClassAnalysis) and symbol.name.startswith("Test"):
                test_cases: list[TestCase] = []
                for method in symbol.methods:
                    if method.name.startswith("test_"):
                        test_cases.append(TestCase(test_case_identity=method.identity))
                test_item = TestItem(
                    test_file_path=test_file_path,
                    test_kind=test_kind,
                    test_class_identity=symbol.identity,
                    test_cases=tuple(test_cases),
                )

                if source_file_exists is None:
                    unknown_root_items.append(test_item)
                else:
                    source_symbol = _find_source_target(
                        test_class=symbol, source_file_analysis=source_file_exists[1]
                    )
                    if source_symbol is None:
                        unknown_root_items.append(test_item)
                    else:
                        items.append(
                            SourceInventoryItem(
                                test_item=test_item,
                                target_identity=source_symbol.identity,
                                target_kind=source_symbol.kind,
                            )
                        )

        inventories.append(
            SourceInventory(
                source_file_path=expected_source_file_path,
                items=tuple(items),
                unknown_items=tuple(unknown_root_items),
                unknown_cases=tuple(unknown_root_cases),
            )
        )

    if error_files:
        return Failure(
            ProjectInventoryError(
                message="invalid test files",
                project_name=project_context.config.name,
                project_root=project_context.project_root,
                error_files=tuple(error_files),
                duplicates=(),
            )
        )

    return Success(tuple(inventories))
