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
    for symbol in file_analysis.analysis.symbols:
        for dependency in symbol.dependencies:
            if dependency.target.symbol_id == identity.symbol_id and (
                min_start_line is None or min_start_line > symbol.location.start_line
            ):
                min_start_line = symbol.location.start_line

    return min_start_line
