import ast

from griffe import Alias
from gyomu_schema.schemas.python.import_analysis import ImportAnalysis, ImportKind


def analyze_import(
    alias: Alias,
    name: str,
    source_lines: list[str],
) -> ImportAnalysis | None:
    """Analyzes an import statement and returns its details.

    Args:
        alias (Alias): Import alias information
        name (str): Local name of the imported symbol
        source_lines (list[str]): Source code lines

    Returns:
        ImportAnalysis | None: Resulting import analysis details
    """
    target_path = alias.target_path
    attr = alias.as_dict()
    # print(attr)
    # print(f"path: {alias.path}")
    # print(f"target-path: {alias.target_path}")
    # print(f"canonical_path: {alias.canonical_path}")
    assert attr["lineno"]
    assert alias.alias_lineno
    assert alias.alias_endlineno
    target_line = source_lines[int(attr["lineno"]) - 1]
    kind = ImportKind.MODULE
    if target_line.strip().startswith("from"):
        kind = ImportKind.SYMBOL
    if kind == ImportKind.MODULE:
        return None
    return ImportAnalysis(
        imported_name=target_path,
        local_name=name,
        kind=kind,
        start_line=alias.alias_lineno,
        end_line=alias.alias_endlineno,
    )


def analyze_ast_import(ast: ast.Import) -> list[ImportAnalysis]:
    """Analyzes an AST import node and returns a list of import analysis details.

    Analyzes an AST import node and returns a list of import analysis details.

    Args:
        ast (ast.Import): AST import node

    Returns:
        list[ImportAnalysis]: List of import analysis details
    """
    analysis_list: list[ImportAnalysis] = []
    for name_attr in ast.names:
        imported_name = name_attr.name
        local_name = (
            name_attr.asname
            if name_attr.asname is not None
            else imported_name.split(".", maxsplit=1)[0]
        )
        end_lineno = ast.end_lineno if ast.end_lineno is not None else ast.lineno
        analysis_list.append(
            ImportAnalysis(
                imported_name=imported_name,
                local_name=local_name,
                kind=ImportKind.MODULE,
                start_line=ast.lineno,
                end_line=end_lineno,
            )
        )

    return analysis_list
