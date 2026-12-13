import ast

from gyomu_python_analysis.analysis.analyzers.ast.statement import analyze_statement
from gyomu_python_analysis.analysis.analyzers.context import SymbolContext
from gyomu_schema.schemas.python.type.expression import (
    AnnotationAssignStatementAnalysis,
    ClassStatementAnalysis,
    FunctionDefStatementAnalysis,
    NameExpressionAnalysis,
    StatementKind,
)
from gyomu_schema.schemas.python.type.structure import LiteralValue

from packages.python_analysis.tests.unit.analysis.analyzers.ast.helper import (
    assert_expression_type,
    find_function,
)


def analyze_class_functions(
    context: SymbolContext,
    function_name: str,
) -> list[ClassStatementAnalysis]:
    function = find_function("cls", function_name)
    target_statements: list[ClassStatementAnalysis] = []
    for stmt in function.body:
        if isinstance(stmt, ast.ClassDef):
            result = analyze_statement(stmt, context, None, False)
            assert isinstance(result, ClassStatementAnalysis)
            target_statements.append(result)
    return target_statements


def test_class_with_base(
    context: SymbolContext,
) -> None:
    results = analyze_class_functions(context, "class_with_base")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.CLASSDEF
    assert result.name == "Sample"

    assert len(result.bases) == 1
    base = assert_expression_type(
        result.bases[0],
        NameExpressionAnalysis,
    )
    assert base.name == "BaseClass"

    assert result.keywords == ()
    assert result.decorator_list == ()
    assert result.type_params == ()

    assert len(result.body) == 1
    statement = result.body[0]
    assert statement.kind == StatementKind.PASS


def test_class_with_keywords(
    context: SymbolContext,
) -> None:
    results = analyze_class_functions(context, "class_with_keywords")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.CLASSDEF
    assert result.name == "Sample"

    assert result.bases == ()
    assert len(result.keywords) == 1

    keyword = result.keywords[0]
    assert keyword.arg == "metaclass"

    keyword.value = assert_expression_type(
        keyword.value,
        NameExpressionAnalysis,
    )
    assert keyword.value.name == "MetaClass"

    assert result.decorator_list == ()
    assert result.type_params == ()

    assert len(result.body) == 1
    statement = result.body[0]
    assert statement.kind == StatementKind.PASS


def test_class_with_decorator(
    context: SymbolContext,
) -> None:
    results = analyze_class_functions(context, "class_with_decorator")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.CLASSDEF
    assert result.name == "Sample"

    assert result.bases == ()
    assert result.keywords == ()

    assert len(result.decorator_list) == 1
    decorator = assert_expression_type(
        result.decorator_list[0],
        NameExpressionAnalysis,
    )
    assert decorator.name == "class_decorator"

    assert result.type_params == ()

    assert len(result.body) == 1
    statement = result.body[0]
    assert statement.kind == StatementKind.PASS


def test_class_with_body(
    context: SymbolContext,
) -> None:
    results = analyze_class_functions(context, "class_with_body")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.CLASSDEF
    assert result.name == "Sample"

    assert len(result.bases) == 1
    base = assert_expression_type(
        result.bases[0],
        NameExpressionAnalysis,
    )
    assert base.name == "BaseClass"

    assert result.keywords == ()
    assert result.decorator_list == ()
    assert result.type_params == ()

    assert len(result.body) == 2

    assignment = result.body[0]
    assert isinstance(assignment, AnnotationAssignStatementAnalysis)
    assert assignment.kind == StatementKind.ANNASSIGN

    assignment.target = assert_expression_type(
        assignment.target,
        NameExpressionAnalysis,
    )
    assert assignment.target.name == "value"

    assignment.annotation = assert_expression_type(
        assignment.annotation,
        NameExpressionAnalysis,
    )
    assert assignment.annotation.name == "str"

    assert assignment.value == LiteralValue(value="default")
    assert assignment.simple is True
    method = result.body[1]
    assert isinstance(method, FunctionDefStatementAnalysis)
    assert method.name == "get_value"


def test_class_with_nested_class(
    context: SymbolContext,
) -> None:
    results = analyze_class_functions(context, "class_with_nested_class")

    assert len(results) == 1
    outer = results[0]

    assert outer.kind == StatementKind.CLASSDEF
    assert outer.name == "Outer"
    assert outer.bases == ()
    assert outer.keywords == ()
    assert outer.decorator_list == ()
    assert outer.type_params == ()

    assert len(outer.body) == 1
    inner = outer.body[0]
    assert isinstance(inner, ClassStatementAnalysis)

    assert inner.kind == StatementKind.CLASSDEF
    assert inner.name == "Inner"
    assert inner.bases == ()
    assert inner.keywords == ()
    assert inner.decorator_list == ()
    assert inner.type_params == ()

    assert len(inner.body) == 1
    statement = inner.body[0]
    assert statement.kind == StatementKind.PASS
