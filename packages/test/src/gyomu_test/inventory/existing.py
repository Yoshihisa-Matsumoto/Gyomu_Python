import re
from collections.abc import Callable, Iterable
from pathlib import Path
from time import perf_counter
from typing import Literal

from gyomu_infra.filesystem.file_io import enumerate_files
from gyomu_infra.logger import logger
from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.schemas.config.test.file_mappings import (
    SourceFileMapping,
    SourceFileMappings,
)
from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.method_analysis import MethodAnalysis
from gyomu_schema.schemas.python.symbol import MemberAnalysis, SymbolAnalysis
from gyomu_schema.schemas.python.symbol_base import DeclarationKind
from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    SourceRelativePath,
)
from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestFunctionItem,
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


def _find_target_config(
    test_file_path: ProjectRelativePath,
    source_file_mapping_config: SourceFileMappings | None,
    test_kind: Literal["unit", "integration", "out-of-scope"],
    project_context: ProjectContext,
) -> SourceFileMapping | None:
    if source_file_mapping_config is None:
        return None
    if test_kind == "out-of-scope":
        return None

    for mapping in source_file_mapping_config.mappings:
        source_relative_path = mapping.source_file_path
        next(
            package_root
            for package_root in project_context.package_roots
            if source_relative_path.parts[0] == package_root.module_name
        )

        source_path_without_package = Path(*source_relative_path.parts[1:])
        if test_kind in mapping.test_files_by_mode:
            file_mappings = mapping.test_files_by_mode[test_kind]
            for file_mapping in file_mappings:
                calculated_test_file_path = (
                    Path("tests")
                    / test_kind
                    / source_path_without_package.parent
                    / file_mapping.file
                )
                if calculated_test_file_path == test_file_path:
                    return mapping

    return None


def _resolve_source_file_path(
    test_file_path: ProjectRelativePath,
    target_paths: tuple[SourceRelativePath, ...],
    project_context: ProjectContext,
) -> Result[SourceRelativePath, FileInventoryError]:
    existing_paths = tuple(
        path
        for path in target_paths
        if (project_context.project_root / project_context.source_root / path).is_file()
    )

    if len(existing_paths) == 1:
        return Success(existing_paths[0])

    if len(existing_paths) > 1:
        return Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
                invalid_reason="multiple_module_paths",
            )
        )

    existing_parent_paths = tuple(
        path
        for path in target_paths
        if (
            project_context.project_root / project_context.source_root / path.parent
        ).is_dir()
    )

    if len(existing_parent_paths) == 1:
        return Success(existing_parent_paths[0])

    if len(existing_parent_paths) > 1:
        return Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
                invalid_reason="multiple_module_paths",
            )
        )

    return Failure(
        FileInventoryError(
            project_relative_path=test_file_path,
            missing_annotations=(),
            reference_errors=(),
            invalid_reason="invalid_test_path",
        )
    )


def _get_expected_source_file_path(
    test_file_path: ProjectRelativePath,
    source_file_mapping_config: SourceFileMappings | None,
    test_kind: Literal["unit", "integration", "out-of-scope"],
    project_context: ProjectContext,
) -> Result[SourceRelativePath, FileInventoryError]:
    parts = test_file_path.parts

    if len(parts) < 3 or parts[0] != "tests":
        return Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
                invalid_reason="invalid_test_path",
            )
        )

    target_file_mapping = _find_target_config(
        test_file_path=test_file_path,
        source_file_mapping_config=source_file_mapping_config,
        test_kind=test_kind,
        project_context=project_context,
    )
    if target_file_mapping:
        return Success(target_file_mapping.source_file_path)

    test_file_name = parts[-1]
    if test_file_name.startswith("test_"):
        source_file_name = test_file_name[len("test_") :]
    elif test_file_name.endswith("_test.py"):
        source_file_name = test_file_name[: -len("_test.py")] + ".py"
    else:
        return Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
                invalid_reason="invalid_test_path",
            )
        )

    target_paths = tuple(
        SourceRelativePath(
            Path(package_root.module_name, *parts[2:-1], source_file_name)
        )
        for package_root in project_context.package_roots
    )

    return _resolve_source_file_path(
        test_file_path=test_file_path,
        target_paths=target_paths,
        project_context=project_context,
    )


def _get_test_kind(
    test_file_path: ProjectRelativePath,
) -> Literal["unit", "integration", "out-of-scope"] | None:
    parts = test_file_path.parts

    if len(parts) < 2 or parts[0] != "tests":
        return None

    test_kind = parts[1]
    if test_kind == "unit":
        return "unit"
    if test_kind == "integration":
        return "integration"

    return "out-of-scope"


def _get_expected_source_file(
    project_context: ProjectContext,
    test_file_path: ProjectRelativePath,
    source_file_mapping_config: SourceFileMappings | None,
) -> Result[
    tuple[
        ProjectRelativePath,
        Literal["unit", "integration", "out-of-scope"],
        FileAnalysisContext | None,
    ],
    GyomuTestError | FileInventoryError,
]:
    test_kind = _get_test_kind(test_file_path=test_file_path)

    if test_kind is None:
        return Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
                invalid_reason="invalid_test_path",
            )
        )

    expected_source_file_path_result = _get_expected_source_file_path(
        test_file_path=test_file_path,
        source_file_mapping_config=source_file_mapping_config,
        test_kind=test_kind,
        project_context=project_context,
    )
    if isinstance(expected_source_file_path_result, Failure):
        return expected_source_file_path_result
    expected_source_file_path = (
        project_context.source_root / expected_source_file_path_result.unwrap()
    )

    source_file_exists = (
        project_context.project_root / expected_source_file_path
    ).exists()

    if not source_file_exists:
        return Success((expected_source_file_path, test_kind, None))

    source_file_analysis_result = load_file_analysis_context(
        context=project_context, file_path=expected_source_file_path
    )
    if isinstance(source_file_analysis_result, Failure):
        return source_file_analysis_result.alt(
            lambda error: GyomuTestError("fail to analyze source file").chain(error)
        )
    return Success(
        (expected_source_file_path, test_kind, source_file_analysis_result.unwrap())
    )


def _to_snake_case(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return name.lower()


def _find_preferred_name[T](
    candidates: Iterable[T],
    get_name: Callable[[T], str],
    target_name: str,
) -> T | None:
    candidates = tuple(candidates)

    for item in candidates:
        if get_name(item) == target_name:
            return item

    for item in candidates:
        if get_name(item) == "_" + target_name:
            return item

    return None


def _find_source_target(
    test_class: ClassAnalysis, source_file_analysis: FileAnalysisContext
) -> (
    ClassAnalysis
    | FunctionAnalysis
    | MethodAnalysis
    | VariableAnalysis
    | TypeAliasAnalysis
    | None
):
    if not test_class.name.startswith("Test"):
        return None

    target_name = test_class.name[4:]
    symbols = source_file_analysis.analysis.symbols

    if "_" in target_name:
        parts = target_name.split("_")
        if len(parts) > 2:
            return None

        target_class_name = parts[0]
        target_method_name = _to_snake_case(parts[1])

        target_class = _find_preferred_name(
            (symbol for symbol in symbols if symbol.kind == DeclarationKind.CLASS),
            lambda symbol: symbol.name,
            target_class_name,
        )
        if target_class is not None:
            return _find_preferred_name(
                target_class.methods,
                lambda method: method.name,
                target_method_name,
            )

        return None

    target_class = _find_preferred_name(
        (symbol for symbol in symbols if symbol.kind == DeclarationKind.CLASS),
        lambda symbol: symbol.name,
        target_name,
    )
    if target_class is not None:
        return target_class

    target_function_name = _to_snake_case(target_name)
    target_function = _find_preferred_name(
        (symbol for symbol in symbols if symbol.kind == DeclarationKind.FUNCTION),
        lambda symbol: symbol.name,
        target_function_name,
    )
    if target_function is not None:
        return target_function

    target_type_alias = _find_preferred_name(
        (symbol for symbol in symbols if symbol.kind == DeclarationKind.TYPEALIAS),
        lambda symbol: symbol.name,
        target_name,
    )
    if target_type_alias is not None:
        return target_type_alias

    target_variable_name = _to_snake_case(target_name).upper()
    return _find_preferred_name(
        (symbol for symbol in symbols if symbol.kind == DeclarationKind.VARIABLE),
        lambda symbol: symbol.name,
        target_variable_name,
    )


total_started_at = perf_counter()
started_at = perf_counter()

timings: dict[str, float] = {}
counts: dict[str, int] = {}


def record_timing(name: str, elapsed: float) -> None:
    timings[name] = timings.get(name, 0.0) + elapsed
    counts[name] = counts.get(name, 0) + 1


def collect_existing_test_inventory(
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    project_root_context: ProjectContext,
    source_file_mappings: SourceFileMappings | None,
) -> Result[
    tuple[SourceInventory, ...],
    GyomuTestError | ProjectInventoryError,
]:
    tests_path = project_context.project_root / "tests"

    started_at = perf_counter()
    files = enumerate_files(tests_path, _is_test_file)
    record_timing("enumerate_files", perf_counter() - started_at)
    logger.info("existing test inventory: test_file_count=%d", len(files))

    error_files: list[FileInventoryError] = []

    inventory_parts: dict[
        ProjectRelativePath,
        tuple[
            dict[
                DeclarationIdentity,
                tuple[SymbolAnalysis | MemberAnalysis, list[TestItem]],
            ],
            list[TestItem],
            list[TestFunctionItem],
        ],
    ] = {}

    for file in files:
        started_at = perf_counter()
        test_file_analysis_result = load_file_analysis_context(
            context=project_root_context,
            file_path=ProjectRelativePath(
                file.relative_to(project_root_context.project_root)
            ),
        )
        elapsed = perf_counter() - started_at

        record_timing("load_file_analysis_context", elapsed)

        if isinstance(test_file_analysis_result, Failure):
            return test_file_analysis_result.alt(
                lambda error: GyomuTestError("fail to analyze test file").chain(error)
            )
        test_file_analysis = test_file_analysis_result.unwrap()

        test_file_path = ProjectRelativePath(
            file.relative_to(project_context.project_root)
        )
        started_at = perf_counter()
        expected_source_file_result = _get_expected_source_file(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=source_file_mappings,
        )
        record_timing("_get_expected_source_file", perf_counter() - started_at)
        if isinstance(expected_source_file_result, Failure):
            failure = expected_source_file_result.failure()
            if isinstance(failure, GyomuTestError):
                return Failure(failure)
            error_files.append(failure)
            continue

        expected_source_file_path, test_kind, source_file_exists = (
            expected_source_file_result.unwrap()
        )

        (
            inventory_items,
            inventory_unknown_items,
            inventory_unknown_cases,
        ) = inventory_parts.setdefault(
            expected_source_file_path,
            ({}, [], []),
        )

        for symbol in test_file_analysis.analysis.symbols:
            if isinstance(symbol, FunctionAnalysis):
                if symbol.name.startswith("test_"):
                    inventory_unknown_cases.append(
                        TestFunctionItem(
                            test_file_path=test_file_path,
                            test_kind=test_kind,
                            test_case=TestCase(test_case_identity=symbol.identity),
                        )
                    )

            elif isinstance(symbol, ClassAnalysis) and symbol.name.startswith("Test"):
                test_cases = tuple(
                    TestCase(test_case_identity=method.identity)
                    for method in symbol.methods
                    if method.name.startswith("test_")
                )
                test_item = TestItem(
                    test_file_path=test_file_path,
                    test_kind=test_kind,
                    test_class_identity=symbol.identity,
                    test_cases=test_cases,
                )

                if source_file_exists is None:
                    inventory_unknown_items.append(test_item)
                    continue

                started_at = perf_counter()
                source_symbol = _find_source_target(
                    test_class=symbol,
                    source_file_analysis=source_file_exists,
                )
                record_timing("_find_source_target", perf_counter() - started_at)

                if source_symbol is None:
                    inventory_unknown_items.append(test_item)
                    continue

                source_symbol_identity = source_symbol.identity
                existing_item = inventory_items.get(source_symbol_identity)

                if existing_item is None:
                    inventory_items[source_symbol_identity] = (
                        source_symbol,
                        [test_item],
                    )
                else:
                    existing_symbol, existing_test_items = existing_item
                    existing_test_items.append(test_item)

                    # Keep the original target symbol and append the test.
                    inventory_items[source_symbol_identity] = (
                        existing_symbol,
                        existing_test_items,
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
    logger.info(
        "existing test inventory timing: total=%.3fs, "
        "enumerate_files=%.3fs (%d calls), "
        "load_file_analysis_context=%.3fs (%d calls), "
        "_get_expected_source_file=%.3fs (%d calls), "
        "_find_source_target=%.3fs (%d calls)",
        perf_counter() - total_started_at,
        timings.get("enumerate_files", 0.0),
        counts.get("enumerate_files", 0),
        timings.get("load_file_analysis_context", 0.0),
        counts.get("load_file_analysis_context", 0),
        timings.get("_get_expected_source_file", 0.0),
        counts.get("_get_expected_source_file", 0),
        timings.get("_find_source_target", 0.0),
        counts.get("_find_source_target", 0),
    )
    return Success(
        tuple(
            SourceInventory(
                source_file_path=source_file_path,
                items=tuple(
                    SourceInventoryItem(
                        target_symbol=target_symbol,
                        test_items=tuple(test_items),
                    )
                    for target_symbol, test_items in items.values()
                ),
                unknown_items=tuple(unknown_items),
                unknown_cases=tuple(unknown_cases),
            )
            for source_file_path, (
                items,
                unknown_items,
                unknown_cases,
            ) in inventory_parts.items()
        )
    )
