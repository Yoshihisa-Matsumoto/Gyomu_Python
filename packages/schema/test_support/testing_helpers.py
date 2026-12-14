from pathlib import Path
from typing import Literal

from gyomu_schema.schemas.config.test.model_defaults import Parameter
from gyomu_schema.schemas.python.location import SourceLocation
from gyomu_schema.schemas.python.symbol import MemberAnalysis, SymbolAnalysis
from gyomu_schema.schemas.python.type.type_analysis import TypeAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
)
from gyomu_schema.schemas.testing.helper import (
    ExistingHelperInventoryItem,
    HelperConfig,
    HelperFileAllocation,
    HelperFileInventory,
    HelperInventoryItem,
    HelperReconcileResult,
    HelperUpdate,
    ParameterInfo,
)
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestFunctionItem,
    TestItem,
)

from packages.schema.test_support.python_helpers import (
    create_declaration_identity,
    create_function_analysis,
    create_source_location,
    simple_create_declaration_identity,
)
from packages.schema.test_support.python_type_helpers import create_type_analysis


def create_parameter_info(
    name: str = "arg",
    parameter_type: TypeAnalysis = create_type_analysis("str"),
    default: Parameter | None = None,
) -> ParameterInfo:
    return ParameterInfo(
        name=name,
        parameter_type=parameter_type,
        default=default,
    )


def create_helper_inventory_item(
    target_identity: DeclarationIdentity = simple_create_declaration_identity(
        id="Test"
    ),
    function_name: str = "create_test",
    parameters: tuple[ParameterInfo, ...] = tuple(),
) -> HelperInventoryItem:
    return HelperInventoryItem(
        target_identity=target_identity,
        function_name=function_name,
        parameters=parameters,
    )


def create_existing_helper_inventory_item(
    target_identity: DeclarationIdentity = simple_create_declaration_identity(
        id="Test"
    ),
    function_name: str = "create_test",
    parameters: tuple[ParameterInfo, ...] = tuple(),
    location: SourceLocation = create_source_location(),
) -> ExistingHelperInventoryItem:
    return ExistingHelperInventoryItem(
        target_identity=target_identity,
        function_name=function_name,
        parameters=parameters,
        location=location,
    )


def create_helper_update(
    file_path: ProjectRelativePath = ProjectRelativePath(Path("tmp")),
    expected: HelperInventoryItem = create_helper_inventory_item(),
    existing: HelperInventoryItem = create_helper_inventory_item(),
) -> HelperUpdate:
    return HelperUpdate(
        file_path=file_path,
        expected=expected,
        existing=existing,
    )


def create_helper_file_inventory(
    file_path: ProjectRelativePath = ProjectRelativePath(Path("tmp")),
    items: tuple[ExistingHelperInventoryItem, ...] = (
        create_existing_helper_inventory_item(),
    ),
    source_lines: tuple[str, ...] = ("",),
) -> HelperFileInventory:
    return HelperFileInventory(
        file_path=file_path,
        items=items,
        source_lines=source_lines,
    )


def create_helper_reconcile_result(
    create: tuple[HelperInventoryItem, ...] = tuple(),
    update: tuple[HelperUpdate, ...] = tuple(),
    unchanged: tuple[ExistingHelperInventoryItem, ...] = tuple(),
    delete_candidates: tuple[ExistingHelperInventoryItem, ...] = tuple(),
) -> HelperReconcileResult:
    return HelperReconcileResult(
        create=create,
        update=update,
        unchanged=unchanged,
        delete_candidates=delete_candidates,
    )


def create_helper_file_allocation(
    path: PythonPath = PythonPath("test"),
    helper_filename: str = "helpers.py",
) -> HelperFileAllocation:
    return HelperFileAllocation(
        path=path,
        helper_filename=helper_filename,
    )


def create_helper_config(
    helper_directory: str = "test_support",
    file_allocation: tuple[HelperFileAllocation, ...] = (),
) -> HelperConfig:
    return HelperConfig(
        helper_directory=helper_directory,
        file_allocation=file_allocation,
    )


def create_test_case(
    test_case_identity: DeclarationIdentity = create_declaration_identity(),
    __test__: bool = False,
) -> TestCase:
    return TestCase(
        test_case_identity=test_case_identity,
        __test__=__test__,
    )


def create_test_item(
    test_file_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    test_kind: Literal["unit", "integration", "out-of-scope"] = "unit",
    test_class_identity: DeclarationIdentity = create_declaration_identity(),
    test_cases: tuple[TestCase, ...] = (),
    __test__: bool = False,
) -> TestItem:
    return TestItem(
        test_file_path=test_file_path,
        test_kind=test_kind,
        test_class_identity=test_class_identity,
        test_cases=test_cases,
        __test__=__test__,
    )


def create_source_inventory_item(
    target_symbol: SymbolAnalysis | MemberAnalysis = create_function_analysis(),
    test_items: tuple[TestItem, ...] = (create_test_item(),),
) -> SourceInventoryItem:
    return SourceInventoryItem(
        target_symbol=target_symbol,
        test_items=test_items,
    )


def create_source_inventory(
    source_file_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    items: tuple[SourceInventoryItem, ...] = (),
    unknown_items: tuple[TestItem, ...] = (),
    unknown_cases: tuple[TestFunctionItem, ...] = (),
) -> SourceInventory:
    return SourceInventory(
        source_file_path=source_file_path,
        items=items,
        unknown_items=unknown_items,
        unknown_cases=unknown_cases,
    )


def create_test_function_item(
    test_file_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    test_kind: Literal["unit", "integration", "out-of-scope"] = "unit",
    test_case: TestCase = create_test_case(),
) -> TestFunctionItem:
    return TestFunctionItem(
        test_file_path=test_file_path,
        test_kind=test_kind,
        test_case=test_case,
    )
