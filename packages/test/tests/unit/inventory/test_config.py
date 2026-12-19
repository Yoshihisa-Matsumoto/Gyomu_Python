from pathlib import Path

from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.config.test.file_mappings import (
    IndependentTestFile,
    IndependentTestFiles,
    SourceFileMapping,
    SourceFileMappings,
    TestFileConfiguration,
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
    ExcludedUnitTestTargetsError,
    FileMappingValidationError,
    IndependentTestFileValidationError,
    _validate_excluded_unit_test_targets,
    _validate_file_mapping_config,
    _validate_independent_test_config,
    _validate_test_configuration,
    load_project_test_file_config,
)
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_package_root,
    create_resolve_error,
)
from packages.schema.test_support.config_helpers import (
    create_source_file_mapping,
    create_source_file_mappings,
    create_test_file_configuration,
)
from packages.schema.test_support.helpers import create_config_error
from packages.schema.test_support.python_helpers import (
    create_class_analysis,
    create_file_analysis_context,
    simple_create_declaration_identity,
)


class TestLoadProjectTestFilConfig:
    def test_success_load_project_file_mapping_config(
        self,
        mocker: MockerFixture,
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        workspace_context = build_workspace_context()
        config = create_test_file_configuration()
        retrieve_simple_config = mocker.patch(
            "gyomu_test.inventory.config.retrieve_simple_config",
            return_value=Success(config),
        )

        result = load_project_test_file_config(
            project_context=project_context, workspace_context=workspace_context
        )

        assert result == Success(config)
        retrieve_simple_config.assert_called_once_with(
            config_type=TestFileConfiguration,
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
        workspace_context = build_workspace_context()
        error = create_config_error("failed to retrieve config")
        retrieve_simple_config = mocker.patch(
            "gyomu_test.inventory.config.retrieve_simple_config",
            return_value=Failure(error),
        )

        result = load_project_test_file_config(
            project_context=project_context, workspace_context=workspace_context
        )

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), GyomuTestError)
        assert str(result.failure()) == "fail to load project file mapping config"
        retrieve_simple_config.assert_called_once_with(
            config_type=TestFileConfiguration,
            path=FullPath(
                Path("/tmp/packages/project/.gyomu/config/$Package.test.json")
            ),
        )


class TestValidateTestConfiguration:
    def _get_detail_errors(
        self,
        error: GyomuTestError,
    ) -> tuple[
        list[FileMappingValidationError],
        list[IndependentTestFileValidationError],
        list[ExcludedUnitTestTargetsError],
    ]:
        assert isinstance(error.__cause__, ValidationError)
        valiidation_error = error.__cause__
        assert valiidation_error.details
        file_errors = valiidation_error.details["file_mapping_errors"]
        assert isinstance(file_errors, list)
        independent_errors = valiidation_error.details["independent_test_errors"]
        assert isinstance(independent_errors, list)
        excluded_unit_test_errors = valiidation_error.details[
            "excluded_unit_test_errors"
        ]
        assert isinstance(excluded_unit_test_errors, list)
        return file_errors, independent_errors, excluded_unit_test_errors

    def test_test_file_config_when_none(self) -> None:
        project_context = build_project_context()
        workspace_context = build_workspace_context()
        result = _validate_test_configuration(
            test_file_config=None,
            project_context=project_context,
            workspace_context=workspace_context,
        )

        assert result == Success(None)

    def test_test_file_config_when_independent_test_errors_exist(
        self,
    ) -> None:
        project_context = build_project_context()
        workspace_context = build_workspace_context()
        first_test_file_path = ProjectRelativePath(Path("tests/unit/test_result.py"))

        test_file_config = TestFileConfiguration(
            source_file_mappings=SourceFileMappings(mappings=()),
            independent_test_files=IndependentTestFiles(
                files=(
                    IndependentTestFile(
                        test_file_path=first_test_file_path,
                    ),
                    IndependentTestFile(
                        test_file_path=first_test_file_path,
                    ),
                )
            ),
        )

        result = _validate_test_configuration(
            test_file_config=test_file_config,
            project_context=project_context,
            workspace_context=workspace_context,
        )

        assert isinstance(result, Failure)

    def test_test_file_config_when_file_mapping_errors_exist(
        self,
    ) -> None:
        project_context = build_project_context()
        workspace_context = build_workspace_context()
        source_file_path = SourceRelativePath(Path("unknown_package/module.py"))
        test_file_config = TestFileConfiguration(
            source_file_mappings=SourceFileMappings(
                mappings=(
                    SourceFileMapping(
                        source_file_path=source_file_path,
                        test_files_by_mode={},
                    ),
                )
            ),
            independent_test_files=IndependentTestFiles(files=()),
        )

        result = _validate_test_configuration(
            test_file_config=test_file_config,
            project_context=project_context,
            workspace_context=workspace_context,
        )

        assert isinstance(result, Failure)

    def test_test_file_config_when_exclude_test_errors_exist(
        self,
    ) -> None:
        project_context = build_project_context()
        workspace_context = build_workspace_context()
        test_file_config = TestFileConfiguration(
            excluded_unit_test_targets=(
                simple_create_declaration_identity(),
                simple_create_declaration_identity(),
            )
        )

        result = _validate_test_configuration(
            test_file_config=test_file_config,
            project_context=project_context,
            workspace_context=workspace_context,
        )

        assert isinstance(result, Failure)

    def test_test_file_config_when_both_validation_errors_exist(
        self,
    ) -> None:
        project_context = build_project_context()
        workspace_context = build_workspace_context()
        source_file_path = SourceRelativePath(Path("unknown_package/module.py"))
        first_test_file_path = ProjectRelativePath(Path("tests/unit/test_result.py"))

        test_file_config = TestFileConfiguration(
            source_file_mappings=SourceFileMappings(
                mappings=(
                    SourceFileMapping(
                        source_file_path=source_file_path,
                        test_files_by_mode={},
                    ),
                )
            ),
            independent_test_files=IndependentTestFiles(
                files=(
                    IndependentTestFile(
                        test_file_path=first_test_file_path,
                    ),
                    IndependentTestFile(
                        test_file_path=first_test_file_path,
                    ),
                )
            ),
            excluded_unit_test_targets=(
                simple_create_declaration_identity(),
                simple_create_declaration_identity(),
            ),
        )

        result = _validate_test_configuration(
            test_file_config=test_file_config,
            project_context=project_context,
            workspace_context=workspace_context,
        )

        assert isinstance(result, Failure)

        validation_error = result.failure()
        assert isinstance(validation_error, GyomuTestError)
        file_errors, independent_errors, exclude_test_errors = self._get_detail_errors(
            validation_error
        )
        assert file_errors == [
            {
                "code": "invalid_source_file_path",
                "source_file_path": source_file_path,
                "test_kind": None,
                "test_file_path": None,
                "values": {"source_file_path": source_file_path},
            }
        ]
        assert independent_errors == [
            {
                "code": "duplicate_independent_test_file_path",
                "test_file_path": first_test_file_path,
            },
        ]
        assert exclude_test_errors == [
            {
                "code": "invalid_identity",
                "target": simple_create_declaration_identity("test::Test"),
            },
            {
                "code": "duplicate_identity",
                "target": simple_create_declaration_identity("test::Test"),
            },
        ]

    def test_test_file_config_when_no_validation_errors(
        self,
    ) -> None:
        project_context = build_project_context()
        workspace_context = build_workspace_context()
        test_file_config = TestFileConfiguration(
            source_file_mappings=SourceFileMappings(mappings=()),
            independent_test_files=IndependentTestFiles(files=()),
        )

        result = _validate_test_configuration(
            test_file_config=test_file_config,
            project_context=project_context,
            workspace_context=workspace_context,
        )

        assert result == Success(test_file_config)


class TestValidateFileMappingConfig:
    def _get_file_mapping_validation_errors(
        self,
        error: GyomuTestError,
    ) -> list[FileMappingValidationError]:
        assert isinstance(error.__cause__, ValidationError)
        valiidation_error = error.__cause__
        assert valiidation_error.details
        errors = valiidation_error.details["file_mapping_errors"]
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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        # 既存のテストで使っている方法で ValidationError の details を取得する
        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors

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
        file_mapping_errors: list[FileMappingValidationError] = []
        result = _validate_file_mapping_config(
            file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )

        assert isinstance(result, Success)

        errors = file_mapping_errors
        assert any(
            error["code"] == "invalid_test_file_path"
            and error["source_file_path"] == source_path
            and error["test_kind"] == "unit"
            and error["test_file_path"] == test_path
            and error["values"]["test_file_path"] == test_path
            for error in errors
        )


class TestValidateIndependentTestConfig:
    def test_validate_independent_test_config_when_module_path_is_duplicated(
        self,
    ) -> None:
        first_test_file_path = ProjectRelativePath(Path("tests/unit/test_result.py"))
        second_test_file_path = ProjectRelativePath(
            Path("tests/unit/test_result_helpers.py")
        )
        independent_test_files = IndependentTestFiles(
            files=(
                IndependentTestFile(
                    test_file_path=first_test_file_path,
                ),
                IndependentTestFile(
                    test_file_path=second_test_file_path,
                ),
            )
        )
        errors: list[IndependentTestFileValidationError] = []

        result = _validate_independent_test_config(
            independent_test_files=independent_test_files,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert errors == []

    def test_validate_independent_test_config_when_test_file_path_is_duplicated(
        self,
    ) -> None:
        test_file_path = ProjectRelativePath(Path("tests/unit/test_independent.py"))
        independent_test_files = IndependentTestFiles(
            files=(
                IndependentTestFile(
                    test_file_path=test_file_path,
                ),
                IndependentTestFile(
                    test_file_path=test_file_path,
                ),
            )
        )
        errors: list[IndependentTestFileValidationError] = []

        result = _validate_independent_test_config(
            independent_test_files=independent_test_files,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert errors == [
            {
                "code": "duplicate_independent_test_file_path",
                "test_file_path": test_file_path,
            }
        ]

    def test_validate_independent_test_config_when_no_duplicates(
        self,
    ) -> None:
        first_test_file_path = ProjectRelativePath(Path("tests/unit/test_result.py"))
        second_test_file_path = ProjectRelativePath(Path("tests/unit/test_zipfile.py"))
        independent_test_files = IndependentTestFiles(
            files=(
                IndependentTestFile(
                    test_file_path=first_test_file_path,
                ),
                IndependentTestFile(
                    test_file_path=second_test_file_path,
                ),
            )
        )
        errors: list[IndependentTestFileValidationError] = []

        result = _validate_independent_test_config(
            independent_test_files=independent_test_files,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert errors == []

    def test_validate_independent_test_config_when_no_files(
        self,
    ) -> None:
        independent_test_files = IndependentTestFiles(files=())
        errors: list[IndependentTestFileValidationError] = []

        result = _validate_independent_test_config(
            independent_test_files=independent_test_files,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert errors == []


class TestValidateExcludedUnitTestTargets:
    def test_success(self, mocker: MockerFixture) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")
        workspace_context = build_workspace_context()
        mocker.patch(
            "gyomu_test.inventory.config.resolve_workspace_symbol_or_method",
            return_value=Success(
                (
                    create_file_analysis_context(),
                    create_class_analysis(
                        name="User",
                        identity=identity,
                    ),
                )
            ),
        )
        errors: list[ExcludedUnitTestTargetsError] = []

        result = _validate_excluded_unit_test_targets(
            excluded_unit_test_targets=(identity,),
            workspace_context=workspace_context,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert result.unwrap() is None
        assert errors == []

    def test_duplicate_identity(self, mocker: MockerFixture) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")
        workspace_context = build_workspace_context()
        mocker.patch(
            "gyomu_test.inventory.config.resolve_workspace_symbol_or_method",
            return_value=Success(
                (
                    create_file_analysis_context(),
                    create_class_analysis(
                        name="User",
                        identity=identity,
                    ),
                )
            ),
        )
        errors: list[ExcludedUnitTestTargetsError] = []

        result = _validate_excluded_unit_test_targets(
            excluded_unit_test_targets=(identity, identity),
            workspace_context=workspace_context,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert result.unwrap() is None
        assert errors == [
            ExcludedUnitTestTargetsError(
                code="duplicate_identity",
                target=identity,
            )
        ]

    def test_invalid_identity(self, mocker: MockerFixture) -> None:
        identity = simple_create_declaration_identity("my_package.user::Unknown")
        workspace_context = build_workspace_context()
        mocker.patch(
            "gyomu_test.inventory.config.resolve_workspace_symbol_or_method",
            return_value=Success(None),
        )
        errors: list[ExcludedUnitTestTargetsError] = []

        result = _validate_excluded_unit_test_targets(
            excluded_unit_test_targets=(identity,),
            workspace_context=workspace_context,
            errors=errors,
        )

        assert isinstance(result, Success)
        assert result.unwrap() is None
        assert errors == [
            ExcludedUnitTestTargetsError(
                code="invalid_identity",
                target=identity,
            )
        ]

    def test_resolve_failure(self, mocker: MockerFixture) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")
        workspace_context = build_workspace_context()
        error = create_resolve_error("failed to resolve symbol")
        mocker.patch(
            "gyomu_test.inventory.config.resolve_workspace_symbol_or_method",
            return_value=Failure(error),
        )
        errors: list[ExcludedUnitTestTargetsError] = []

        result = _validate_excluded_unit_test_targets(
            excluded_unit_test_targets=(identity,),
            workspace_context=workspace_context,
            errors=errors,
        )

        assert isinstance(result, Failure)
        gyomu_test_error = result.failure()
        assert gyomu_test_error.message == "fail to search excluded unit test target"
        assert gyomu_test_error.__cause__ is error
        assert errors == []
