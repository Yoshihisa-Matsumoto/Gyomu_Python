import ast

from gyomu_python_analysis.analysis.analyzers.ast.statement import analyze_statement
from gyomu_python_analysis.analysis.analyzers.context import SymbolContext
from gyomu_schema.schemas.python.type.expression import (
    AstAlias,
    ImportFromStatementAnalysis,
    ImportStatementAnalysis,
    StatementKind,
)

from packages.python_analysis.tests.unit.analysis.analyzers.ast.helper import (
    find_function,
)


def analyze_import_functions(
    context: SymbolContext,
    function_name: str,
) -> list[ImportStatementAnalysis]:
    function = find_function("import", function_name)
    target_statements: list[ImportStatementAnalysis] = []
    for stmt in function.body:
        if isinstance(stmt, ast.Import):
            result = analyze_statement(stmt, context, None, False)
            assert isinstance(result, ImportStatementAnalysis)
            target_statements.append(result)
    return target_statements


def analyze_import_from_functions(
    context: SymbolContext,
    function_name: str,
) -> list[ImportFromStatementAnalysis]:
    function = find_function("import", function_name)
    target_statements: list[ImportFromStatementAnalysis] = []
    for stmt in function.body:
        if isinstance(stmt, ast.ImportFrom):
            result = analyze_statement(stmt, context, None, False)
            assert isinstance(result, ImportFromStatementAnalysis)
            target_statements.append(result)
    return target_statements


def test_import(
    context: SymbolContext,
) -> None:
    results = analyze_import_functions(context, "calculate_import")

    assert len(results) == 2
    math_alias = results[0]
    path_alias = results[1]

    assert math_alias.kind == StatementKind.IMPORT
    assert len(math_alias.names) == 1
    math_name = math_alias.names[0]
    assert math_name == AstAlias(
        name="math",
        asname=None,
        lineno=3,
        col_offset=11,
        end_lineno=3,
        end_col_offset=15,
    )

    assert path_alias.kind == StatementKind.IMPORT
    assert len(path_alias.names) == 1
    path_name = path_alias.names[0]
    assert path_name == AstAlias(
        name="os.path",
        asname="path",
        lineno=4,
        col_offset=11,
        end_lineno=4,
        end_col_offset=26,
    )


def test_import_from(
    context: SymbolContext,
) -> None:
    results = analyze_import_from_functions(context, "calculate_import_from")

    assert len(results) == 3
    decimal_import = results[0]
    counter_import = results[1]
    pathlib_import = results[2]

    assert decimal_import.kind == StatementKind.IMPORT_FROM
    assert decimal_import.module == "decimal"
    assert decimal_import.level == 0
    assert len(decimal_import.names) == 1
    decimal_name = decimal_import.names[0]
    assert decimal_name == AstAlias(
        name="Decimal",
        asname=None,
        lineno=10,
        col_offset=24,
        end_lineno=10,
        end_col_offset=31,
    )

    assert counter_import.kind == StatementKind.IMPORT_FROM
    assert counter_import.module == "collections"
    assert counter_import.level == 0
    assert len(counter_import.names) == 1
    counter_name = counter_import.names[0]
    assert counter_name == AstAlias(
        name="Counter",
        asname="ValueCounter",
        lineno=11,
        col_offset=28,
        end_lineno=11,
        end_col_offset=51,
    )

    assert pathlib_import.kind == StatementKind.IMPORT_FROM
    assert pathlib_import.module == "pathlib"
    assert pathlib_import.level == 0
    assert len(pathlib_import.names) == 2
    pathlib_name1 = pathlib_import.names[0]
    pathlib_name2 = pathlib_import.names[1]
    assert pathlib_name1 == AstAlias(
        name="Path",
        asname=None,
        lineno=12,
        col_offset=24,
        end_lineno=12,
        end_col_offset=28,
    )
    assert pathlib_name2 == AstAlias(
        name="PurePath",
        asname="BasePath",
        lineno=12,
        col_offset=30,
        end_lineno=12,
        end_col_offset=50,
    )


def test_import_from_relative(
    context: SymbolContext,
) -> None:
    results = analyze_import_from_functions(context, "load_import_from")

    assert len(results) == 2
    models_import = results[0]
    repositories_import = results[1]

    assert models_import.kind == StatementKind.IMPORT_FROM
    assert models_import.module == "models"
    assert models_import.level == 1
    assert len(models_import.names) == 1
    models_name = models_import.names[0]
    assert models_name == AstAlias(
        name="User",
        asname=None,
        lineno=24,
        col_offset=24,
        end_lineno=24,
        end_col_offset=28,
    )

    assert repositories_import.kind == StatementKind.IMPORT_FROM
    assert repositories_import.module == "repositories.user_repository"
    assert repositories_import.level == 2
    assert len(repositories_import.names) == 1
    repositories_name = repositories_import.names[0]
    assert repositories_name == AstAlias(
        name="UserRepository",
        asname="Repository",
        lineno=25,
        col_offset=47,
        end_lineno=25,
        end_col_offset=75,
    )
