from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext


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
