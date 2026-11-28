from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.types import DeclarationIdentity


def get_import_insertion_line(file_analysis: FileAnalysisContext) -> int:
    min_start_line: int = 9999
    for symbol in file_analysis.analysis.symbols:
        start_line = symbol.location.start_line
        if min_start_line > start_line:
            min_start_line = start_line

    max_import_line: int = 0
    for import_symbol in file_analysis.analysis.imports:
        if (
            import_symbol.end_line < min_start_line
            and import_symbol.end_line > max_import_line
        ):
            max_import_line = import_symbol.end_line
    return max_import_line


def get_referenced_source_line(
    file_analysis: FileAnalysisContext, identity: DeclarationIdentity
) -> int | None:
    min_start_line: int | None = None

    function_name = identity.get_symbol_name() + "("
    target_line: int | None = None
    for line_index, source_line in enumerate(file_analysis.source_lines):
        if function_name in source_line:
            target_line = line_index + 1
            break

    if target_line is None:
        return None

    for symbol in file_analysis.analysis.symbols:
        if (
            symbol.location.start_line <= target_line
            and symbol.location.end_line >= target_line
        ):
            return symbol.location.start_line
        # for dependency in symbol.dependencies:
        #     if dependency.target.symbol_id == identity.symbol_id and (
        #         min_start_line is None or min_start_line > symbol.location.start_line
        #     ):
        #         min_start_line = symbol.location.start_line

        #     break
    return min_start_line
