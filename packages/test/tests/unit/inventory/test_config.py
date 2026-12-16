from pathlib import Path

from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.config.test.file_mappings import (
    SourceFileMappings,
    TestFileMapping,
    TestFileMappingCriteriaForMethods,
    TestFileMappingCriteriaForSymbols,
)
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    ProjectRelativePath,
    SourceRelativePath,
    SymbolId,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_test.error.test import GyomuTestError
from gyomu_test.inventory.config import (
    FileMappingValidationError,
    _validate_file_mapping_config,
    load_project_file_mapping_config,
)
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    create_package_root,
)
from packages.schema.test_support.config_helpers import (
    create_source_file_mapping,
    create_source_file_mappings,
)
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
        project_context = build_project_context()
        result = _validate_file_mapping_config(
            file_mappings=None, project_context=project_context
        )

        assert result == Success(None)

    def _get_file_mapping_validation_errors(
        self,
        error: GyomuTestError,
    ) -> list[FileMappingValidationError]:
        assert isinstance(error.__cause__, ValidationError)
        valiidation_error = error.__cause__
        assert valiidation_error.details
        errors = valiidation_error.details["errors"]
        assert isinstance(errors, list)
        return errors

    def test_target_mapped_to_multiple_test_files(self) -> None:
        target_symbol_id = SymbolId("package.user.validate_user")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                            TestFileMapping(
                                file=Path("test_user_extra.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                            TestFileMapping(
                                file=Path("test_user_third.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        # 既存のテストで使っている方法で ValidationError の details を取得する
        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "target_mapped_to_multiple_test_files"
            and error["source_file_path"] == SourceRelativePath(Path("package/user.py"))
            and error["test_kind"] == "unit"
            and error["test_file_path"] == Path("test_user_extra.py")
            and error["values"]["target_symbol_id"] == target_symbol_id
            and error["values"]["previous_test_file_path"] == Path("test_user.py")
            for error in errors
        )
        assert any(
            error["code"] == "target_mapped_to_multiple_test_files"
            and error["test_file_path"] == Path("test_user_third.py")
            and error["values"]["previous_test_file_path"] == Path("test_user.py")
            for error in errors
        )

    def test_method_target_mapped_to_multiple_test_files(self) -> None:
        target_symbol_id = SymbolId("package.user.User")
        target_declaration_id = DeclarationId("package.user.User.validate")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user.py"),
                                criteria=TestFileMappingCriteriaForMethods(
                                    target_symbol_id=target_symbol_id,
                                    target_declaration_ids=(target_declaration_id,),
                                ),
                            ),
                            TestFileMapping(
                                file=Path("test_user_extra.py"),
                                criteria=TestFileMappingCriteriaForMethods(
                                    target_symbol_id=target_symbol_id,
                                    target_declaration_ids=(target_declaration_id,),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "target_mapped_to_multiple_test_files"
            and error["source_file_path"] == SourceRelativePath(Path("package/user.py"))
            and error["test_kind"] == "unit"
            and error["test_file_path"] == Path("test_user_extra.py")
            and error["values"]["target_symbol_id"] == target_symbol_id
            and error["values"]["target_declaration_id"] == target_declaration_id
            and error["values"]["previous_test_file_path"] == Path("test_user.py")
            for error in errors
        )

    def test_same_target_allowed_across_test_modes(self) -> None:
        target_symbol_id = SymbolId("package.user.validate_user")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user_unit.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                        "integration": (
                            TestFileMapping(
                                file=Path("test_user_integration.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Success)
        assert result.unwrap() == file_mappings

    def test_same_target_allowed_across_multiple_module_names(self) -> None:
        target_symbol_id = SymbolId("package.user.validate_user")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user_unit.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                        "integration": (
                            TestFileMapping(
                                file=Path("test_user_integration.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(
                create_package_root(module_name="package2"),
                create_package_root(module_name="package"),
            )
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Success)
        assert result.unwrap() == file_mappings

    def test_fail_with_invalid_module_names(self) -> None:
        target_symbol_id = SymbolId("invalid.user.validate_user")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("invalid/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user_unit.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                        "integration": (
                            TestFileMapping(
                                file=Path("test_user_integration.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "invalid_source_file_path"
            and error["source_file_path"] == SourceRelativePath(Path("invalid/user.py"))
            and error["values"]["source_file_path"]
            == SourceRelativePath(Path("invalid/user.py"))
            for error in errors
        )

    def test_duplicate_target_symbol_ids(self) -> None:
        target_symbol_id = SymbolId("package.user.validate_user")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user.py"),
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(
                                        target_symbol_id,
                                        target_symbol_id,
                                    ),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "duplicate_target_symbol_ids"
            and error["test_file_path"] == Path("test_user.py")
            and error["values"]["symbol_ids"] == (target_symbol_id, target_symbol_id)
            for error in errors
        )

    def test_duplicate_target_declaration_ids(self) -> None:
        target_symbol_id = SymbolId("package.user.User")
        target_declaration_id = DeclarationId("package.user.User.validate")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/user.py")),
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=Path("test_user.py"),
                                criteria=TestFileMappingCriteriaForMethods(
                                    target_symbol_id=target_symbol_id,
                                    target_declaration_ids=(
                                        target_declaration_id,
                                        target_declaration_id,
                                    ),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "duplicate_target_declaration_ids"
            and error["test_file_path"] == Path("test_user.py")
            and error["values"]["declaration_ids"]
            == (target_declaration_id, target_declaration_id)
            for error in errors
        )

    def test_duplicate_source_file_mapping(self) -> None:
        source_path = SourceRelativePath(Path("package/user.py"))

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=source_path,
                    test_files_by_mode={},
                ),
                create_source_file_mapping(
                    source_file_path=source_path,
                    test_files_by_mode={},
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "duplicate_source_file_mapping"
            and error["source_file_path"] == source_path
            and error["values"]["source_file_path"] == source_path
            for error in errors
        )

    def test_duplicate_test_file_mapping(self) -> None:
        source_path = SourceRelativePath(Path("package/user.py"))
        test_path = Path("test_user.py")
        target_symbol_id = SymbolId("package.user.validate_user")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=source_path,
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=test_path,
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                            TestFileMapping(
                                file=test_path,
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(target_symbol_id,),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "duplicate_test_file_mapping"
            and error["source_file_path"] == source_path
            and error["test_kind"] == "unit"
            and error["test_file_path"] == test_path
            and error["values"]["test_file_path"] == test_path
            for error in errors
        )

    def test_invalid_test_file_path_when_absolute(self) -> None:
        source_path = SourceRelativePath(Path("package/user.py"))
        test_path = Path("/tests/test_user.py")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=source_path,
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=test_path,
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(
                                        SymbolId("package.user.validate_user"),
                                    ),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "invalid_test_file_path"
            and error["source_file_path"] == source_path
            and error["test_kind"] == "unit"
            and error["test_file_path"] == test_path
            and error["values"]["test_file_path"] == test_path
            for error in errors
        )

    def test_invalid_test_file_path_when_parent_directory_reference(self) -> None:
        source_path = SourceRelativePath(Path("package/user.py"))
        test_path = Path("../tests/test_user.py")

        file_mappings = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=source_path,
                    test_files_by_mode={
                        "unit": (
                            TestFileMapping(
                                file=test_path,
                                criteria=TestFileMappingCriteriaForSymbols(
                                    target_symbol_ids=(
                                        SymbolId("package.user.validate_user"),
                                    ),
                                ),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )
        result = _validate_file_mapping_config(
            file_mappings, project_context=project_context
        )

        assert isinstance(result, Failure)

        errors = self._get_file_mapping_validation_errors(result.failure())

        assert any(
            error["code"] == "invalid_test_file_path"
            and error["source_file_path"] == source_path
            and error["test_kind"] == "unit"
            and error["test_file_path"] == test_path
            and error["values"]["test_file_path"] == test_path
            for error in errors
        )
