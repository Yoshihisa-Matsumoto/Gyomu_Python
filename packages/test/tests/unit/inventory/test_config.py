from pathlib import Path

from gyomu_schema.schemas.config.test.file_mappings import SourceFileMappings
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.schemas.types import FullPath
from gyomu_test.error.test import GyomuTestError
from gyomu_test.inventory.config import (
    _validate_file_mapping_config,
    load_project_file_mapping_config,
)
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import build_project_context
from packages.schema.test_support.config_helpers import create_source_file_mappings
from packages.schema.test_support.helpers import create_config_error


class TestLoadProjectFileMappingConfig:
    def test_success_load_project_file_mapping_config(
        self,
        mocker: MockerFixture,
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        config = create_source_file_mappings()
        retrieve_simple_config = mocker.patch(
            "gyomu_test.inventory.config.retrieve_simple_config",
            return_value=Success(config),
        )

        result = load_project_file_mapping_config(
            project_context=project_context,
        )

        assert result == Success(config)
        retrieve_simple_config.assert_called_once_with(
            config_type=SourceFileMappings,
            path=FullPath(
                Path("/tmp/packages/project/.gyomu/config/$Package.test.json")
            ),
        )

    def test_failure_load_project_file_mapping_config(
        self,
        mocker: MockerFixture,
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        error = create_config_error("failed to retrieve config")
        retrieve_simple_config = mocker.patch(
            "gyomu_test.inventory.config.retrieve_simple_config",
            return_value=Failure(error),
        )

        result = load_project_file_mapping_config(
            project_context=project_context,
        )

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), GyomuTestError)
        assert str(result.failure()) == "fail to load project file mapping config"
        retrieve_simple_config.assert_called_once_with(
            config_type=SourceFileMappings,
            path=FullPath(
                Path("/tmp/packages/project/.gyomu/config/$Package.test.json")
            ),
        )


class TestValidateFileMappingConfig:
    def test_validate_file_mapping_config_when_none(self) -> None:
        result = _validate_file_mapping_config(file_mappings=None)

        assert result == Success(None)
