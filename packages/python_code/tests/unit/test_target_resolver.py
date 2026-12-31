from pathlib import Path

from gyomu_python_code.target_resolver import resolve_python_code_targets
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.schemas.types import FullPath
from pytest_mock import MockFixture
from returns.result import Success

from packages.python_analysis.test_support.helpers import build_project_context
from packages.schema.test_support.python_helpers import (
    create_file_analysis_context,
    create_file_analysis_metadata,
    create_function_analysis,
)


class TestResolvePythonCodeTargets:
    def test_return_valid_targets(self, tmp_path: Path, mocker: MockFixture) -> None:
        target_function = create_function_analysis()
        project_context = build_project_context(project_root=FullPath(tmp_path))
        file_path = ProjectRelativePath(Path("user.py"))
        (tmp_path / file_path).touch()
        file_analysis_context = create_file_analysis_context(
            metadata=create_file_analysis_metadata(
                symbols={target_function.identity: target_function}
            )
        )
        load_mocker = mocker.patch(
            "gyomu_python_code.target_resolver.load_file_analysis_context",
            return_value=Success(file_analysis_context),
        )

        result = resolve_python_code_targets(
            target_identities=(target_function.identity,),
            project_context=project_context,
            file_path=file_path,
        )

        assert isinstance(result, Success)
        collection = result.unwrap()
        assert collection.file_path == file_path
        assert collection.file_analysis_context is file_analysis_context
        assert len(collection.targets) == 1
        target = collection.targets[0]
        assert target.target_identity is target_function.identity
        assert target.existing_location is target_function.location
        load_mocker.assert_called_once_with(
            context=project_context, file_path=file_path
        )
