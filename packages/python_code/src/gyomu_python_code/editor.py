from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.types import ProjectRelativePath, SymbolId
from returns.result import Failure, Result, Success

from gyomu_python_code.error.edit import PythonCodeEditError
from gyomu_python_code.models import (
    PythonCodeGenerator,
    PythonCodeSourceRange,
    PythonCodeTarget,
    PythonFileCodeTargetCollection,
    PythonSourceCode,
)


def _get_target_sort_key(
    target: PythonCodeTarget,
) -> tuple[int, str]:
    if target.existing_location is None:
        return (0, target.target_identity.symbol_id)

    return (
        -target.existing_location.start_line,
        target.target_identity.symbol_id,
    )


def _aggregate_target_collection(
    target_collection: PythonFileCodeTargetCollection,
) -> dict[SymbolId, tuple[PythonCodeTarget, ...]]:
    temp_dict: dict[SymbolId, list[PythonCodeTarget]] = {}

    for target in target_collection.targets:
        targets = temp_dict.setdefault(target.target_identity.symbol_id, [])
        targets.append(target)

    sorted_items = sorted(
        temp_dict.items(),
        key=lambda item: min(_get_target_sort_key(target) for target in item[1]),
    )

    return {
        symbol_id: tuple(sorted(targets, key=_get_target_sort_key))
        for symbol_id, targets in sorted_items
    }


def _aggregate_targets_by_source_range(
    targets: tuple[PythonCodeTarget, ...],
    file_analysis_context: FileAnalysisContext,
    file_path: ProjectRelativePath,
) -> Result[dict[PythonCodeSourceRange, list[PythonCodeTarget]], PythonCodeEditError]:

    class_attributes_targets: dict[PythonCodeSourceRange, list[PythonCodeTarget]] = {}

    for target in targets:
        if target.existing_location is None:
            parent_identity = target.target_identity.get_parent()
            if parent_identity is None:
                return Failure(
                    PythonCodeEditError(
                        "validation error. parent symbol should exist",
                        file_path=file_path,
                        target_identity=target.target_identity,
                    )
                )
            parent_symbol = file_analysis_context.metadata.symbols.get(parent_identity)
            if parent_symbol is None:
                return Failure(
                    PythonCodeEditError(
                        "validation error. parent symbol should exist",
                        file_path=file_path,
                        target_identity=parent_identity,
                    )
                )
            parent_location = parent_symbol.location
            if parent_location is None:
                return Failure(
                    PythonCodeEditError(
                        "validation error. parent symbol should exist",
                        file_path=file_path,
                        target_identity=parent_identity,
                    )
                )
            source_range = PythonCodeSourceRange(
                parent_location.end_line, parent_location.end_line
            )
            class_attributes_targets.setdefault(source_range, []).append(target)
        else:
            source_range = PythonCodeSourceRange(
                target.existing_location.start_line - 1,
                target.existing_location.end_line,
            )
            class_attributes_targets.setdefault(source_range, []).append(target)
    return Success(class_attributes_targets)


def edit_python_code[T](
    target_collection: PythonFileCodeTargetCollection,
    source_code: PythonSourceCode,
    context: T,
    generator: PythonCodeGenerator[T],
) -> Result[PythonSourceCode, PythonCodeEditError]:
    targets_per_symbol = _aggregate_target_collection(
        target_collection=target_collection
    )

    update_file_lines = list(source_code.lines)
    for _, targets in targets_per_symbol.items():
        is_top_level = targets[0].target_identity.is_top_level()
        if is_top_level:
            for target in targets:
                generated_code = generator.generate(target=target, context=context)
                if not generated_code.endswith("\n"):
                    generated_code += "\n"
                generated_code_lines = generated_code.splitlines(keepends=True)
                if target.existing_location is None:
                    update_file_lines.append("")
                    update_file_lines.extend(generated_code_lines)
                else:
                    update_file_lines[
                        target.existing_location.start_line
                        - 1 : target.existing_location.end_line
                    ] = generated_code_lines
        else:
            if target_collection.file_analysis_context is None:
                return Failure(
                    PythonCodeEditError(
                        "target_collection is not validated properly",
                        file_path=target_collection.file_path,
                        details={"target_collection": target_collection},
                    )
                )

            targets_by_source_range_result = _aggregate_targets_by_source_range(
                targets=targets,
                file_analysis_context=target_collection.file_analysis_context,
                file_path=target_collection.file_path,
            )
            if isinstance(targets_by_source_range_result, Failure):
                return targets_by_source_range_result
            class_attriutes_targets = targets_by_source_range_result.unwrap()
            for source_range in sorted(
                class_attriutes_targets,
                key=lambda r: (r.start_index, r.end_index),
                reverse=True,
            ):
                targets = class_attriutes_targets[source_range]
                generated_code_lines: list[str] = []
                for target in targets:
                    generated_code = generator.generate(target=target, context=context)
                    if not generated_code.endswith("\n"):
                        generated_code += "\n"
                    generated_code_lines.extend(
                        generated_code.splitlines(keepends=True)
                    )
                update_file_lines[source_range.start_index : source_range.end_index] = (
                    generated_code_lines
                )

    return Success(PythonSourceCode(lines=tuple(update_file_lines)))
