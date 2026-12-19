from pathlib import Path
from typing import Literal, TypedDict

from gyomu_config.file.retrieve import retrieve_simple_config
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.symbol import (
    resolve_workspace_symbol_or_method,
)
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.config.test.file_mappings import (
    IndependentTestFiles,
    SourceFileMappings,
    TestFileConfiguration,
    TestFileMappingCriteriaForMethods,
    TestFileMappingCriteriaForSymbols,
)
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    ProjectRelativePath,
    SourceRelativePath,
    SymbolId,
)
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure, Result, Success

from gyomu_test.error.test import GyomuTestError


def _get_config_path(root_path: FullPath) -> FullPath:
    """Retrieves the configuration path for a given root path."""

    return root_path / ".gyomu" / "config"


def _get_project_config_path(project_context: ProjectContext) -> FullPath:
    """Retrieves the project default configuration file path."""

    return _get_config_path(project_context.project_root) / "$Package.test.json"


FileMappingValidationErrorCode = Literal[
    "duplicate_source_file_mapping",
    "invalid_test_file_path",
    "duplicate_test_file_mapping",
    "duplicate_target_symbol_ids",
    "duplicate_target_declaration_ids",
    "target_mapped_to_multiple_test_files",
    "invalid_source_file_path",
]

IndependentTestValidationErrorCode = Literal["duplicate_independent_test_file_path",]

ExcludedUnitTestTargetsErrorCode = Literal["invalid_identity", "duplicate_identity"]


class ExcludedUnitTestTargetsError(TypedDict):
    code: ExcludedUnitTestTargetsErrorCode
    target: DeclarationIdentity


class IndependentTestFileValidationError(TypedDict):
    code: IndependentTestValidationErrorCode
    test_file_path: ProjectRelativePath


class FileMappingValidationError(TypedDict):
    code: FileMappingValidationErrorCode
    source_file_path: SourceRelativePath
    test_kind: Literal["unit", "integration"] | None
    test_file_path: Path | None
    values: dict[str, object]


def _create_file_mapping_validation_error(
    *,
    code: FileMappingValidationErrorCode,
    source_file_path: SourceRelativePath,
    test_kind: Literal["unit", "integration"] | None = None,
    test_file_path: Path | None = None,
    values: dict[str, object] | None = None,
) -> FileMappingValidationError:
    return {
        "code": code,
        "source_file_path": source_file_path,
        "test_kind": test_kind,
        "test_file_path": test_file_path,
        "values": values or {},
    }


def _validate_file_mapping_config(
    source_file_mappings: SourceFileMappings,
    project_context: ProjectContext,
    file_mapping_errors: list[FileMappingValidationError],
) -> Result[None, GyomuTestError]:

    source_paths: set[SourceRelativePath] = set()

    for mapping in source_file_mappings.mappings:
        source_path = mapping.source_file_path
        target_module_name = source_path.parts[0]
        found_project_root = any(
            project_root
            for project_root in project_context.package_roots
            if project_root.module_name == target_module_name
        )
        if not found_project_root:
            file_mapping_errors.append(
                _create_file_mapping_validation_error(
                    code="invalid_source_file_path",
                    source_file_path=source_path,
                    values={"source_file_path": source_path},
                )
            )
        elif source_path in source_paths:
            file_mapping_errors.append(
                _create_file_mapping_validation_error(
                    code="duplicate_source_file_mapping",
                    source_file_path=source_path,
                    values={"source_file_path": source_path},
                )
            )
        else:
            source_paths.add(source_path)

        for mode, test_mappings in mapping.test_files_by_mode.items():
            test_paths: set[Path] = set()
            symbol_files: dict[SymbolId, Path] = {}
            method_files: dict[tuple[SymbolId, DeclarationId], Path] = {}

            for test_mapping in test_mappings:
                test_path = test_mapping.file

                if test_path.is_absolute() or ".." in test_path.parts:
                    file_mapping_errors.append(
                        _create_file_mapping_validation_error(
                            code="invalid_test_file_path",
                            source_file_path=source_path,
                            test_kind=mode,
                            test_file_path=test_path,
                            values={"test_file_path": test_path},
                        )
                    )
                if test_path in test_paths:
                    file_mapping_errors.append(
                        _create_file_mapping_validation_error(
                            code="duplicate_test_file_mapping",
                            source_file_path=source_path,
                            test_kind=mode,
                            test_file_path=test_path,
                            values={"test_file_path": test_path},
                        )
                    )
                else:
                    test_paths.add(test_path)

                criteria = test_mapping.criteria

                if isinstance(criteria, TestFileMappingCriteriaForSymbols):
                    target_ids = criteria.target_symbol_ids

                    if len(target_ids) != len(set(target_ids)):
                        file_mapping_errors.append(
                            _create_file_mapping_validation_error(
                                code="duplicate_target_symbol_ids",
                                source_file_path=source_path,
                                test_kind=mode,
                                test_file_path=test_path,
                                values={"symbol_ids": target_ids},
                            )
                        )

                    for target_id in target_ids:
                        previous_path = symbol_files.get(target_id)
                        if previous_path is not None and previous_path != test_path:
                            file_mapping_errors.append(
                                _create_file_mapping_validation_error(
                                    code="target_mapped_to_multiple_test_files",
                                    source_file_path=source_path,
                                    test_kind=mode,
                                    test_file_path=test_path,
                                    values={
                                        "target_symbol_id": target_id,
                                        "previous_test_file_path": previous_path,
                                    },
                                )
                            )
                        else:
                            symbol_files[target_id] = test_path

                elif isinstance(criteria, TestFileMappingCriteriaForMethods):
                    declaration_ids = criteria.target_declaration_ids

                    if len(declaration_ids) != len(set(declaration_ids)):
                        file_mapping_errors.append(
                            _create_file_mapping_validation_error(
                                code="duplicate_target_declaration_ids",
                                source_file_path=source_path,
                                test_kind=mode,
                                test_file_path=test_path,
                                values={"declaration_ids": declaration_ids},
                            )
                        )

                    for declaration_id in declaration_ids:
                        target_key = (criteria.target_symbol_id, declaration_id)
                        previous_path = method_files.get(target_key)

                        if previous_path is not None and previous_path != test_path:
                            file_mapping_errors.append(
                                _create_file_mapping_validation_error(
                                    code="target_mapped_to_multiple_test_files",
                                    source_file_path=source_path,
                                    test_kind=mode,
                                    test_file_path=test_path,
                                    values={
                                        "target_symbol_id": criteria.target_symbol_id,
                                        "target_declaration_id": declaration_id,
                                        "previous_test_file_path": previous_path,
                                    },
                                )
                            )
                        else:
                            method_files[target_key] = test_path

    return Success(None)


def _validate_independent_test_config(
    independent_test_files: IndependentTestFiles,
    errors: list[IndependentTestFileValidationError],
) -> Result[None, GyomuTestError]:
    test_file_paths: set[ProjectRelativePath] = set()

    for independent_test_file in independent_test_files.files:
        test_file_path = independent_test_file.test_file_path

        if test_file_path in test_file_paths:
            errors.append(
                {
                    "code": "duplicate_independent_test_file_path",
                    "test_file_path": test_file_path,
                }
            )
        else:
            test_file_paths.add(test_file_path)

    return Success(None)


def _validate_excluded_unit_test_targets(
    excluded_unit_test_targets: tuple[DeclarationIdentity, ...],
    workspace_context: WorkspaceContext,
    errors: list[ExcludedUnitTestTargetsError],
) -> Result[None, GyomuTestError]:
    identities: set[DeclarationIdentity] = set()
    for identity in excluded_unit_test_targets:
        if identity in identities:
            errors.append(
                ExcludedUnitTestTargetsError(code="duplicate_identity", target=identity)
            )
            continue
        identities.add(identity)

        search_result = resolve_workspace_symbol_or_method(
            declaration_identity=identity, workspace_context=workspace_context
        )
        if isinstance(search_result, Failure):
            return search_result.alt(
                lambda error: GyomuTestError(
                    "fail to search excluded unit test target"
                ).chain(error)
            )
        search_target = search_result.unwrap()
        if search_target is None:
            errors.append(
                ExcludedUnitTestTargetsError(code="invalid_identity", target=identity)
            )
    return Success(None)


def _validate_test_configuration(
    test_file_config: TestFileConfiguration | None,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
) -> Result[TestFileConfiguration | None, GyomuTestError]:
    if test_file_config is None:
        return Success(None)
    file_mapping_errors: list[FileMappingValidationError] = []

    if test_file_config.source_file_mappings:
        source_result = _validate_file_mapping_config(
            source_file_mappings=test_file_config.source_file_mappings,
            project_context=project_context,
            file_mapping_errors=file_mapping_errors,
        )
        if isinstance(source_result, Failure):
            return source_result

    independent_test_errors: list[IndependentTestFileValidationError] = []

    if test_file_config.independent_test_files:
        independent_result = _validate_independent_test_config(
            independent_test_files=test_file_config.independent_test_files,
            errors=independent_test_errors,
        )
        if isinstance(independent_result, Failure):
            return independent_result

    excluded_unit_test_errors: list[ExcludedUnitTestTargetsError] = []
    if test_file_config.excluded_unit_test_targets:
        excluded_result = _validate_excluded_unit_test_targets(
            excluded_unit_test_targets=test_file_config.excluded_unit_test_targets,
            errors=excluded_unit_test_errors,
            workspace_context=workspace_context,
        )
        if isinstance(excluded_result, Failure):
            return excluded_result

    if file_mapping_errors or independent_test_errors or excluded_unit_test_errors:
        return Failure(
            GyomuTestError("fail to validate project test file config").chain(
                ValidationError(
                    message="Invalid project test file config",
                    details={
                        "file_mapping_errors": file_mapping_errors,
                        "independent_test_errors": independent_test_errors,
                        "excluded_unit_test_errors": excluded_unit_test_errors,
                    },
                )
            )
        )
    return Success(test_file_config)


def load_project_test_file_config(
    project_context: ProjectContext, workspace_context: WorkspaceContext
) -> Result[TestFileConfiguration | None, GyomuTestError]:
    result = retrieve_simple_config(
        config_type=TestFileConfiguration,
        path=_get_project_config_path(project_context=project_context),
    ).alt(
        lambda error: GyomuTestError("fail to load project file mapping config").chain(
            error
        )
    )
    if isinstance(result, Failure):
        return result
    return _validate_test_configuration(
        test_file_config=result.unwrap(),
        project_context=project_context,
        workspace_context=workspace_context,
    )
