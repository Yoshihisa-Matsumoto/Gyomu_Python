from pathlib import Path

from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.path.conversion import (
    project_relative_path_to_source_relative_path,
)
from gyomu_python_analysis.path.workspace import (
    project_relative_path_to_workspace_relative_path,
)
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.cls import inherits_from_pydantic_basemodel
from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SymbolId,
)
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestItem,
)
from returns.result import Failure, Result, Success

from gyomu_test.error.inventory import ProjectInventoryError
from gyomu_test.error.test import GyomuTestError


def _build_test_class_name(identity: DeclarationIdentity) -> str:
    """Build a test class name from a declaration identity."""

    symbol_name = identity.get_symbol_name()
    declaration_name = identity.get_declaration_name()

    if declaration_name is None:
        return f"Test{_to_pascal_case(symbol_name)}"

    return f"Test{_to_pascal_case(symbol_name)}_{_to_pascal_case(declaration_name)}"


def _to_pascal_case(name: str) -> str:
    """Convert a snake_case name to PascalCase."""

    return "".join(part.capitalize() for part in name.strip("_").split("_"))


def _build_test_file_path(
    source_file_path: ProjectRelativePath,
    project: ProjectContext,
) -> ProjectRelativePath:
    """Build the unit test file path for a source file."""
    source_relative_path = project_relative_path_to_source_relative_path(
        source_file_path,
        project,
    )
    return ProjectRelativePath(
        Path("tests/unit")
        / source_relative_path.parent
        / f"test_{source_relative_path.stem}.py"
    )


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
) -> DeclarationIdentity:
    """Build the declaration identity for a test class."""
    test_module_path = _build_test_module_path(
        test_file_path=test_file_path,
        project_context=project_context,
        workspace_context=workspace_context,
    )
    test_class_name = _build_test_class_name(source_identity)
    test_symbol_id = SymbolId(f"{test_module_path}::{test_class_name}")

    return DeclarationIdentity.create_from_symbol_id(test_symbol_id)


def _build_test_item(
    source_identity: DeclarationIdentity,
    test_file_path: ProjectRelativePath,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
) -> TestItem:
    """Build a unit test item for a source declaration."""
    test_class_identity = _build_test_class_identity(
        test_file_path=test_file_path,
        source_identity=source_identity,
        project_context=project_context,
        workspace_context=workspace_context,
    )

    return TestItem(
        test_file_path=test_file_path,
        test_kind="unit",
        test_class_identity=test_class_identity,
        test_cases=(),
    )


def collect_source_inventory(
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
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

        items: list[SourceInventoryItem] = []

        test_file_path = _build_test_file_path(
            source_file_path=file, project=project_context
        )
        for symbol in file_analysis.analysis.symbols:
            if not isinstance(symbol, FunctionAnalysis | ClassAnalysis):
                continue

            test_items: list[TestItem] = []
            if isinstance(symbol, FunctionAnalysis):
                test_item = _build_test_item(
                    source_identity=symbol.identity,
                    test_file_path=test_file_path,
                    project_context=project_context,
                    workspace_context=workspace_context,
                )
                test_items.append(test_item)
            else:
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
                    test_item = _build_test_item(
                        source_identity=symbol.identity,
                        test_file_path=test_file_path,
                        project_context=project_context,
                        workspace_context=workspace_context,
                    )
                    test_items.append(test_item)

                for method in symbol.methods:
                    if method.name != "__init__":
                        test_method_item = _build_test_item(
                            source_identity=method.identity,
                            test_file_path=test_file_path,
                            project_context=project_context,
                            workspace_context=workspace_context,
                        )
                        items.append(
                            SourceInventoryItem(
                                target_identity=method.identity,
                                target_kind=method.kind,
                                test_items=(test_method_item,),
                                unknown_cases=(),
                            )
                        )

            if test_items:
                items.append(
                    SourceInventoryItem(
                        target_identity=symbol.identity,
                        target_kind=symbol.kind,
                        test_items=tuple(test_items),
                        unknown_cases=(),
                    )
                )

        if items:
            inventories.append(
                SourceInventory(
                    source_file_path=file,
                    items=tuple(items),
                    unknown_cases=(),
                )
            )

    return Success(tuple(inventories))
