from pathlib import Path
from typing import Literal, TypedDict

from gyomu_config.file.retrieve import retrieve_simple_config
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.config.test.file_mappings import (
    SourceFileMappings,
    TestFileMappingCriteriaForMethods,
    TestFileMappingCriteriaForSymbols,
)
from gyomu_schema.schemas.python.types import (
    DeclarationId,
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
    file_mappings: SourceFileMappings | None, project_context: ProjectContext
) -> Result[SourceFileMappings | None, GyomuTestError]:
    if file_mappings is None:
        return Success(None)

    errors: list[FileMappingValidationError] = []
    source_paths: set[SourceRelativePath] = set()

    for mapping in file_mappings.mappings:
        source_path = mapping.source_file_path
        target_module_name = source_path.parts[0]
        found_project_root = any(
            project_root
            for project_root in project_context.package_roots
            if project_root.module_name == target_module_name
        )
        if not found_project_root:
            errors.append(
                _create_file_mapping_validation_error(
                    code="invalid_source_file_path",
                    source_file_path=source_path,
                    values={"source_file_path": source_path},
                )
            )
        elif source_path in source_paths:
            errors.append(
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
                    errors.append(
                        _create_file_mapping_validation_error(
                            code="invalid_test_file_path",
                            source_file_path=source_path,
                            test_kind=mode,
                            test_file_path=test_path,
                            values={"test_file_path": test_path},
                        )
                    )
                if test_path in test_paths:
                    errors.append(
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
                        errors.append(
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
                            errors.append(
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
                        errors.append(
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
                            errors.append(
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
    if errors:
        return Failure(
            GyomuTestError("fail to validate project file mapping config").chain(
                ValidationError(
                    message="Invalid project file mapping config",
                    details={"errors": errors},
                )
            )
        )

    return Success(file_mappings)


def load_project_file_mapping_config(
    project_context: ProjectContext,
) -> Result[SourceFileMappings | None, GyomuTestError]:
    result = retrieve_simple_config(
        config_type=SourceFileMappings,
        path=_get_project_config_path(project_context=project_context),
    ).alt(
        lambda error: GyomuTestError("fail to load project file mapping config").chain(
            error
        )
    )
    if isinstance(result, Failure):
        return result
    return _validate_file_mapping_config(
        file_mappings=result.unwrap(), project_context=project_context
    )
