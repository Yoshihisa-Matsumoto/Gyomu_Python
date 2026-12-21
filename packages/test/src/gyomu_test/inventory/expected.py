from pathlib import Path
from typing import Literal

from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.path.conversion import (
    project_relative_path_to_source_relative_path,
)
from gyomu_python_analysis.path.workspace import (
    project_relative_path_to_workspace_relative_path,
)
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.cls import (
    inherits_from_protocol,
    inherits_from_pydantic_basemodel,
)
from gyomu_schema.schemas.config.test.file_mappings import (
    SourceFileMapping,
    SourceFileMappings,
    TestFileMapping,
    TestFileMappingCriteriaForSymbols,
)
from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.symbol import MemberAnalysis, SymbolAnalysis
from gyomu_schema.schemas.python.symbol_base import DeclarationKind
from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SourceRelativePath,
    SymbolId,
)
from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.schemas.python.visibility import Visibility
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestItem,
)
from returns.result import Failure, Result, Success

from gyomu_test.error.inventory import ProjectInventoryError
from gyomu_test.error.test import GyomuTestError


def _build_test_class_name(
    identity: DeclarationIdentity, symbol_kind: DeclarationKind
) -> str:
    """Build a test class name from a declaration identity."""

    symbol_name = identity.get_symbol_name()
    declaration_name = identity.get_declaration_name()

    if declaration_name is None:
        if symbol_kind == DeclarationKind.CLASS:
            return f"Test{_to_pascal_case_for_class(symbol_name)}"
        return f"Test{_to_pascal_case(symbol_name)}"

    return (
        f"Test{_to_pascal_case_for_class(symbol_name)}_"
        f"{_to_pascal_case_for_class(declaration_name)}"
    )


def _to_pascal_case_for_class(name: str) -> str:
    """Convert a snake_case name to PascalCase."""

    return "".join(
        part[0].upper() + part[1:] for part in name.strip("_").split("_") if part
    )


def _to_pascal_case(name: str) -> str:
    """Convert a snake_case name to PascalCase."""

    return "".join(
        part[0].upper() + part[1:].lower()
        for part in name.strip("_").split("_")
        if part
    )


def _get_target_test_file_mappings(
    source_file_mapping: SourceFileMapping | None,
    symbol: SymbolAnalysis,
    test_mode: Literal["unit", "integration"],
) -> tuple[TestFileMapping, ...]:
    if source_file_mapping is None:
        return ()

    target_file_mappings = source_file_mapping.test_files_by_mode.get(test_mode, ())

    mappings: list[TestFileMapping] = []
    for mapping in target_file_mappings:
        if isinstance(mapping.criteria, TestFileMappingCriteriaForSymbols):
            if symbol.identity.symbol_id in mapping.criteria.target_symbol_ids:
                mappings.append(mapping)
        elif (
            symbol.identity.symbol_id == mapping.criteria.target_symbol_id
            and symbol.identity.declaration_id
            in mapping.criteria.target_declaration_ids
        ):
            mappings.append(mapping)

    return tuple(mappings)


def _build_test_file_paths_per_mode(
    source_file_path: ProjectRelativePath,
    project_context: ProjectContext,
    source_file_mapping: SourceFileMapping | None,
    symbol: SymbolAnalysis,
    test_mode: Literal["unit", "integration"],
) -> tuple[ProjectRelativePath, ...]:
    """Build the unit test file path for a source file."""

    source_relative_path = project_relative_path_to_source_relative_path(
        source_file_path,
        project_context,
    )
    next(
        package_root
        for package_root in project_context.package_roots
        if source_relative_path.parts[0] == package_root.module_name
    )

    source_path_without_package = Path(*source_relative_path.parts[1:])
    test_file_mappings = _get_target_test_file_mappings(
        source_file_mapping=source_file_mapping, symbol=symbol, test_mode=test_mode
    )
    if not test_file_mappings:
        if test_mode == "unit":
            return (
                ProjectRelativePath(
                    Path("tests/unit")
                    / source_path_without_package.parent
                    / f"test_{source_relative_path.stem}.py"
                ),
            )
        else:
            return ()
    else:
        return tuple(
            ProjectRelativePath(
                Path("tests")
                / test_mode
                / source_path_without_package.parent
                / test_file_mapping.file
            )
            for test_file_mapping in test_file_mappings
        )


TestFilePathWithMode = tuple[
    ProjectRelativePath,
    Literal["unit", "integration"],
]


def _build_test_file_paths(
    source_file_path: ProjectRelativePath,
    project_context: ProjectContext,
    source_file_mapping: SourceFileMapping | None,
    symbol: SymbolAnalysis,
) -> tuple[TestFilePathWithMode, ...]:
    unit_paths = _build_test_file_paths_per_mode(
        source_file_path=source_file_path,
        project_context=project_context,
        source_file_mapping=source_file_mapping,
        symbol=symbol,
        test_mode="unit",
    )
    integration_paths = _build_test_file_paths_per_mode(
        source_file_path=source_file_path,
        project_context=project_context,
        source_file_mapping=source_file_mapping,
        symbol=symbol,
        test_mode="integration",
    )
    unit_paths_with_mode: tuple[TestFilePathWithMode, ...] = tuple(
        (path, "unit") for path in unit_paths
    )
    integration_paths_with_mode: tuple[TestFilePathWithMode, ...] = tuple(
        (path, "integration") for path in integration_paths
    )

    return unit_paths_with_mode + integration_paths_with_mode


def _build_test_module_path(
    test_file_path: ProjectRelativePath,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
) -> PythonPath:
    """Build a Python module path from a test file path."""
    workspace_relative_path = project_relative_path_to_workspace_relative_path(
        path=test_file_path,
        project_context=project_context,
        workspace_context=workspace_context,
    )
    if workspace_relative_path.name == "__init__.py":
        module_path = workspace_relative_path.parent
    else:
        module_path = workspace_relative_path.with_suffix("")

    return PythonPath(".".join(module_path.parts))


def _build_test_class_identity(
    test_file_path: ProjectRelativePath,
    source_identity: DeclarationIdentity,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
    symbol_kind: DeclarationKind,
) -> DeclarationIdentity:
    """Build the declaration identity for a test class."""
    test_module_path = _build_test_module_path(
        test_file_path=test_file_path,
        project_context=project_context,
        workspace_context=workspace_context,
    )
    test_class_name = _build_test_class_name(source_identity, symbol_kind)
    test_symbol_id = SymbolId(f"{test_module_path}::{test_class_name}")

    return DeclarationIdentity.create_from_symbol_id(test_symbol_id)


def _build_test_item(
    source_identity: DeclarationIdentity,
    test_file_path: ProjectRelativePath,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
    test_kind: Literal["unit", "integration"],
    symbol_kind: DeclarationKind,
) -> TestItem:
    """Build a unit test item for a source declaration."""
    test_class_identity = _build_test_class_identity(
        test_file_path=test_file_path,
        source_identity=source_identity,
        project_context=project_context,
        workspace_context=workspace_context,
        symbol_kind=symbol_kind,
    )

    return TestItem(
        test_file_path=test_file_path,
        test_kind=test_kind,
        test_class_identity=test_class_identity,
        test_cases=(),
    )


def _get_source_file_mapping(
    source_file_mappings: SourceFileMappings | None, file_path: SourceRelativePath
) -> SourceFileMapping | None:
    if source_file_mappings is None:
        return None
    return next(
        (
            mapping
            for mapping in source_file_mappings.mappings
            if mapping.source_file_path == file_path
        ),
        None,
    )


def collect_source_inventory(
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
    source_file_mappings: SourceFileMappings | None,
) -> Result[
    tuple[SourceInventory, ...],
    GyomuTestError | ProjectInventoryError,
]:
    inventories: list[SourceInventory] = []

    for file in project_context.included_files:
        file_result = load_file_analysis_context(project_context, file)

        if isinstance(file_result, Failure):
            return file_result.alt(
                lambda error: GyomuTestError(message="fail to load source").chain(error)
            )

        file_analysis = file_result.unwrap()

        source_file_mapping = _get_source_file_mapping(
            source_file_mappings=source_file_mappings,
            file_path=project_relative_path_to_source_relative_path(
                path=file, context=project_context
            ),
        )

        items_by_identity: dict[
            DeclarationIdentity,
            tuple[SymbolAnalysis | MemberAnalysis, list[TestItem]],
        ] = {}

        for symbol in file_analysis.analysis.symbols:
            if not isinstance(
                symbol,
                FunctionAnalysis | ClassAnalysis | VariableAnalysis | TypeAliasAnalysis,
            ):
                continue

            test_file_paths_result = _build_test_file_paths(
                source_file_path=file,
                project_context=project_context,
                source_file_mapping=source_file_mapping,
                symbol=symbol,
            )

            if isinstance(symbol, FunctionAnalysis):
                for test_file_path, test_kind in test_file_paths_result:
                    test_item = _build_test_item(
                        source_identity=symbol.identity,
                        test_file_path=test_file_path,
                        project_context=project_context,
                        workspace_context=workspace_context,
                        test_kind=test_kind,
                        symbol_kind=symbol.kind,
                    )
                    if symbol.identity not in items_by_identity:
                        items_by_identity[symbol.identity] = (symbol, [])
                    items_by_identity[symbol.identity][1].append(test_item)

                continue
            if isinstance(symbol, VariableAnalysis):
                if symbol.visibility == Visibility.PUBLIC and symbol.type is not None:
                    for test_file_path, test_kind in test_file_paths_result:
                        test_item = _build_test_item(
                            source_identity=symbol.identity,
                            test_file_path=test_file_path,
                            project_context=project_context,
                            workspace_context=workspace_context,
                            test_kind=test_kind,
                            symbol_kind=symbol.kind,
                        )
                        if symbol.identity not in items_by_identity:
                            items_by_identity[symbol.identity] = (symbol, [])
                        items_by_identity[symbol.identity][1].append(test_item)
                continue
            if isinstance(symbol, TypeAliasAnalysis):
                if (
                    symbol.visibility == Visibility.PUBLIC
                    and symbol.alias_type is not None
                ):
                    for test_file_path, test_kind in test_file_paths_result:
                        test_item = _build_test_item(
                            source_identity=symbol.identity,
                            test_file_path=test_file_path,
                            project_context=project_context,
                            workspace_context=workspace_context,
                            test_kind=test_kind,
                            symbol_kind=symbol.kind,
                        )
                        if symbol.identity not in items_by_identity:
                            items_by_identity[symbol.identity] = (symbol, [])
                        items_by_identity[symbol.identity][1].append(test_item)
                continue
            protocol_check_result = inherits_from_protocol(
                symbol,
                file_analysis.analysis,
                workspace_context,
            )
            if isinstance(protocol_check_result, Failure):
                return protocol_check_result.alt(
                    lambda error: GyomuTestError(
                        "fail to check Protocol inheritance"
                    ).chain(error)
                )

            if protocol_check_result.unwrap():
                continue

            pydantic_check_result = inherits_from_pydantic_basemodel(
                symbol, file_analysis.analysis, workspace_context
            )
            if isinstance(pydantic_check_result, Failure):
                return pydantic_check_result.alt(
                    lambda error: GyomuTestError(
                        "fail to check pydantic BaseModel"
                    ).chain(error)
                )

            if pydantic_check_result.unwrap():
                for test_file_path, test_kind in test_file_paths_result:
                    test_item = _build_test_item(
                        source_identity=symbol.identity,
                        test_file_path=test_file_path,
                        project_context=project_context,
                        workspace_context=workspace_context,
                        test_kind=test_kind,
                        symbol_kind=symbol.kind,
                    )
                    if symbol.identity not in items_by_identity:
                        items_by_identity[symbol.identity] = (symbol, [])
                    items_by_identity[symbol.identity][1].append(test_item)

            for method in symbol.methods:
                if method.name == "__init__":
                    continue

                for test_file_path, test_kind in test_file_paths_result:
                    test_item = _build_test_item(
                        source_identity=method.identity,
                        test_file_path=test_file_path,
                        project_context=project_context,
                        workspace_context=workspace_context,
                        test_kind=test_kind,
                        symbol_kind=method.kind,
                    )
                    if method.identity not in items_by_identity:
                        items_by_identity[method.identity] = (method, [])
                    items_by_identity[method.identity][1].append(test_item)

        items = tuple(
            SourceInventoryItem(
                target_symbol=target_symbol,
                test_items=tuple(test_items),
            )
            for target_symbol, test_items in items_by_identity.values()
        )

        if items:
            inventories.append(
                SourceInventory(
                    source_file_path=file,
                    items=items,
                    unknown_items=(),
                    unknown_cases=(),
                )
            )

    return Success(tuple(inventories))
