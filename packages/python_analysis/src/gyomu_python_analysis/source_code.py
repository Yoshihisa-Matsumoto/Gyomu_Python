from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.types import DeclarationIdentity


def get_import_insertion_line(file_analysis: FileAnalysisContext) -> int:
    """Determine the import insertion line in a file.

    Determines the line number where new imports should be inserted in the file.

    Args:
        file_analysis (FileAnalysisContext): The file analysis context containing
            symbols and imports.

    Returns:
        int: The line number after the last existing import before any other symbols.
    """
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
    """Get the source line number for a referenced declaration.

    Finds the source line number associated with a referenced declaration identity in
    the file analysis.

    Args:
        file_analysis (FileAnalysisContext): The file analysis context containing source
            lines and symbols.
        identity (DeclarationIdentity): The declaration identity to locate in the
            source.

    Returns:
        int | None: The start line number of the symbol containing the reference, or
            None if not found.
    """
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
