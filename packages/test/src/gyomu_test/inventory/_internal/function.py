from gyomu_python_analysis.path.conversion import source_relative_path_to_python_path
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.types import PythonPath, SourceRelativePath
from gyomu_schema.schemas.testing.inventory import TestItem
from returns.result import Failure, Result, Success

from gyomu_test.error.test import GyomuTestError
from gyomu_test.helper.inventory.config import get_helper_file_path
from gyomu_test.helper.inventory.naming import _build_helper_name_from_class_name


def generate_function_code_for_pydantic_basemodel(cls: ClassAnalysis) -> str:
    """Generate Python source code for a helper inventory item."""

    return (
        "    def test_schema(self) -> None:\n"
        f"        _assert_json_round_trip({cls.name}, "
        f"{_build_helper_name_from_class_name(cls.name)}())\n"
    )


def generate_class_code(item: TestItem) -> str:
    return f"class {item.test_class_identity.get_symbol_name()}:\n"


def generate_function_code_lines_for_pydantic_basemodel(
    item: TestItem, cls: ClassAnalysis, need_class_code: bool
) -> list[str]:
    source_code = (
        generate_class_code(item) if need_class_code else ""
    ) + generate_function_code_for_pydantic_basemodel(cls)

    return source_code.splitlines(keepends=True)


def generate_import_code_lines(
    cls: ClassAnalysis,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
) -> Result[list[str], GyomuTestError]:

    lines: list[str] = []

    identity = cls.identity
    module_path = identity.get_module_name()
    if module_path != PythonPath(""):
        lines.append(f"from {module_path} import {identity.get_symbol_name()}")
    # _assert_json_round_trip and helper function
    lines.append(
        "from gyomu_schema.utility.serialization import _assert_json_round_trip"
    )
    helper_file_result = get_helper_file_path(
        model_identity=cls.identity, project_context=project_context
    )
    if isinstance(helper_file_result, Failure):
        return helper_file_result

    file_path = helper_file_result.unwrap().relative_to(
        workspace_context.workspace_root.path
    )

    module_path = source_relative_path_to_python_path(
        path=SourceRelativePath(file_path)
    )
    function_name = _build_helper_name_from_class_name(class_name=cls.name)
    lines.append(f"from {module_path} import {function_name}")
    lines.append("\n")
    return Success("\n".join(lines).splitlines(keepends=True))
