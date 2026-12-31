from pathlib import Path

from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_code.editor import edit_python_code
from gyomu_python_code.models import (
    PythonCodeTarget,
    PythonFileCodeTargetCollection,
    PythonSourceCode,
)
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.types import ProjectRelativePath, PythonPath
from returns.result import Success

from packages.python_code.test_support.helpers import (
    create_python_code_target,
    create_python_file_code_target_collection,
)
from packages.schema.test_support.python_helpers import (
    build_declaration_identity_for_class,
    build_declaration_identity_for_class_method,
)


def get_python_source_code(
    file_analysis_context: FileAnalysisContext,
) -> PythonSourceCode:
    return PythonSourceCode(lines=file_analysis_context.source_lines)


def create_python_source_code(
    *lines: str,
) -> PythonSourceCode:
    return PythonSourceCode(
        lines=tuple(f"{line}\n" for line in lines),
    )


class TestEditPythonCode:
    def test_simple_method_add(self, fixture_project: ProjectContext) -> None:
        target_file_path = ProjectRelativePath(Path("src/code/user.py"))
        file_analysis_context = load_file_analysis_context(
            context=fixture_project, file_path=target_file_path
        ).unwrap()
        class_identity = build_declaration_identity_for_class(
            module_path=PythonPath("code.user"), class_name="User"
        )
        new_method_identity = build_declaration_identity_for_class_method(
            class_identity=class_identity, method_name="greet"
        )
        collection: PythonFileCodeTargetCollection = (
            create_python_file_code_target_collection(
                file_path=target_file_path,
                file_analysis_context=file_analysis_context,
                targets=(
                    create_python_code_target(target_identity=new_method_identity),
                ),
            )
        )

        class class_greet:
            def generate(
                self,
                target: PythonCodeTarget,
                context: None,
            ) -> str:
                return "    def greet(self) -> None:\n        pass"

        edit_result = edit_python_code(
            target_collection=collection,
            source_code=get_python_source_code(
                file_analysis_context=file_analysis_context
            ),
            context=None,
            generator=class_greet(),
        )

        assert isinstance(edit_result, Success)
        assert edit_result.unwrap() == create_python_source_code(
            "class User:",
            "    def get_name(self) -> str:",
            '        return "Alice"',
            "    def greet(self) -> None:",
            "        pass",
        )

    def test_simple_method_replace(self, fixture_project: ProjectContext) -> None:
        target_file_path = ProjectRelativePath(Path("src/code/user.py"))
        file_analysis_context = load_file_analysis_context(
            context=fixture_project, file_path=target_file_path
        ).unwrap()
        class_identity = build_declaration_identity_for_class(
            module_path=PythonPath("code.user"), class_name="User"
        )
        replace_method_identity = build_declaration_identity_for_class_method(
            class_identity=class_identity, method_name="get_name"
        )
        replace_method = file_analysis_context.metadata.symbols[replace_method_identity]
        collection: PythonFileCodeTargetCollection = (
            create_python_file_code_target_collection(
                file_path=target_file_path,
                file_analysis_context=file_analysis_context,
                targets=(
                    create_python_code_target(
                        target_identity=replace_method_identity,
                        existing_location=replace_method.location,
                    ),
                ),
            )
        )

        class class_greet:
            def generate(
                self,
                target: PythonCodeTarget,
                context: None,
            ) -> str:
                return '    def get_name(self) -> str:\n        return "Bob"'

        edit_result = edit_python_code(
            target_collection=collection,
            source_code=get_python_source_code(
                file_analysis_context=file_analysis_context
            ),
            context=None,
            generator=class_greet(),
        )

        assert isinstance(edit_result, Success)
        assert edit_result.unwrap() == create_python_source_code(
            "class User:",
            "    def get_name(self) -> str:",
            '        return "Bob"',
        )
