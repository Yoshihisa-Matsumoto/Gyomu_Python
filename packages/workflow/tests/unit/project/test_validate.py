from pathlib import Path

from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_workflow.project.error import (
    PyProjectStructureValidationErrors,
)
from gyomu_workflow.project.validate import (
    validate_python_package_structure,
)
from returns.result import Failure, Success

from packages.workflow.test_support.helpers import (
    build_test_project_structure,
)


class TestValidatePythonPackageStructure:
    def test_returns_success_when_structure_is_valid(self, tmp_path):
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "src/foo/sub/__init__.py": "",
                "src/foo/sub/module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_returns_all_missing_init_files(self, tmp_path):
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "src/bar/py.typed": "",
                "src/bar/module.py": "",
                "src/baz/py.typed": "",
                "src/baz/__init__.py": "",
                "src/baz/sub/module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.project_name == "test-project"
        assert len(error.errors) == 2
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("src/bar")),
            ProjectRelativePath(Path("src/baz/sub")),
        }
        assert all(
            item.message == "__init__.py does not exist" for item in error.errors
        )

    def test_does_not_require_init_for_directory_without_python_files(self, tmp_path):
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "src/docs/README.md": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_requires_init_for_directory_with_python_files_in_descendants(
        self,
        tmp_path,
    ):
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/bar/module.py": "",
            },
        )

        result = validate_python_package_structure(context)
        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, PyProjectStructureValidationErrors)
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("src/foo/bar")),
        }

    def test_requires_init_for_all_directories_in_python_package_tree(
        self,
        tmp_path,
    ):
        context = build_test_project_structure(
            project_root=tmp_path,
            files={"src/foo/bar/baz/module.py": "", "src/foo/__init__.py": ""},
        )

        result = validate_python_package_structure(context)
        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, PyProjectStructureValidationErrors)
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("src/foo/bar/baz")),
            ProjectRelativePath(Path("src/foo/bar")),
            ProjectRelativePath(Path("src/foo")),
        }
        assert len(error.errors) == 3

    def test_requires_init_for_directories_in_unit_test_tree(
        self,
        tmp_path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/foo/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert isinstance(result, Failure)

        error = result.failure()

        assert isinstance(error, PyProjectStructureValidationErrors)
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("tests/unit/foo")),
        }
        assert all(
            item.message == "__init__.py does not exist" for item in error.errors
        )

    def test_requires_init_for_directories_in_integration_test_tree(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/integration/foo/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, PyProjectStructureValidationErrors)
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("tests/integration/foo")),
        }
        assert all(
            item.message == "__init__.py does not exist" for item in error.errors
        )

    def test_does_not_require_init_for_test_directory_without_python_files(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/docs/README.md": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_requires_init_for_nested_directories_in_unit_test_tree(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/foo/bar/baz/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, PyProjectStructureValidationErrors)
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("tests/unit/foo")),
            ProjectRelativePath(Path("tests/unit/foo/bar")),
            ProjectRelativePath(Path("tests/unit/foo/bar/baz")),
        }
        assert all(
            item.message == "__init__.py does not exist" for item in error.errors
        )

    def test_does_not_require_init_for_unit_test_root(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/foo/__init__.py": "",
                "tests/unit/foo/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_does_not_require_init_for_test_root(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/foo/__init__.py": "",
                "tests/unit/foo/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_succeeds_when_integration_test_directory_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/foo/__init__.py": "",
                "tests/unit/foo/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_succeeds_when_unit_test_directory_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/integration/foo/__init__.py": "",
                "tests/integration/foo/test_module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)

    def test_returns_missing_init_files_from_both_test_trees(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
                "tests/unit/foo/test_module.py": "",
                "tests/integration/bar/test_service.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, PyProjectStructureValidationErrors)
        assert {item.path for item in error.errors} == {
            ProjectRelativePath(Path("tests/unit/foo")),
            ProjectRelativePath(Path("tests/integration/bar")),
        }
        assert all(
            item.message == "__init__.py does not exist" for item in error.errors
        )

    def test_succeeds_when_test_root_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_test_project_structure(
            project_root=tmp_path,
            files={
                "src/foo/py.typed": "",
                "src/foo/__init__.py": "",
                "src/foo/module.py": "",
            },
        )

        result = validate_python_package_structure(context)

        assert result == Success(None)
