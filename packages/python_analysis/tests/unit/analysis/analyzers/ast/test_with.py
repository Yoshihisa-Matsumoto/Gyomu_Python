import ast

from gyomu_python_analysis.analysis.analyzers.ast.statement import analyze_statement
from gyomu_python_analysis.analysis.analyzers.context import SymbolContext
from gyomu_schema.schemas.python.type.expression import (
    AssignStatementAnalysis,
    AttributeExpressionAnalysis,
    BinaryOperator,
    BinOpExpressionAnalysis,
    CallExpressionAnalysis,
    NameExpressionAnalysis,
    NoneExpressionAnalysis,
    ReturnStatementAnalysis,
    StatementKind,
    WithStatementAnalysis,
)
from gyomu_schema.schemas.python.type.structure import LiteralValue

from packages.python_analysis.tests.unit.analysis.analyzers.ast.helper import (
    assert_expression_type,
    find_function,
)


def analyze_with_functions(
    context: SymbolContext,
    function_name: str,
) -> list[WithStatementAnalysis]:
    function = find_function("with", function_name)
    target_statements: list[WithStatementAnalysis] = []
    for stmt in function.body:
        if isinstance(stmt, ast.With | ast.AsyncWith):
            result = analyze_statement(stmt, context, None, False)
            assert isinstance(result, WithStatementAnalysis)
            target_statements.append(result)
    return target_statements


def test_simple_with(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "simple_with")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.type_comment is None
    assert result.is_async is False

    assert len(result.items) == 1
    item = result.items[0]

    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert item.context_expr.func.attribute == "open"

    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(
        item.context_expr.args[0],
        LiteralValue,
    )
    assert argument.value == "r"

    assert item.context_expr.keywords == ()

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "file"

    assert len(result.body) == 1
    statement = result.body[0]

    assert statement.kind == StatementKind.RETURN
    assert isinstance(statement, ReturnStatementAnalysis)

    statement.value = assert_expression_type(
        statement.value,
        CallExpressionAnalysis,
    )

    statement.value.func = assert_expression_type(
        statement.value.func,
        AttributeExpressionAnalysis,
    )
    assert statement.value.func.attribute == "read"
    assert statement.value.args == ()
    assert statement.value.keywords == ()


def test_with_multiple(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "with_multiple")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.type_comment is None
    assert result.is_async is False
    assert len(result.items) == 2

    item = result.items[0]
    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert item.context_expr.func.attribute == "open"
    item.context_expr.func.value = assert_expression_type(
        item.context_expr.func.value,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.value.name == "path1"
    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(item.context_expr.args[0], LiteralValue)
    assert argument.value == "r"
    assert item.context_expr.keywords == ()

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "file1"

    item = result.items[1]
    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert item.context_expr.func.attribute == "open"
    item.context_expr.func.value = assert_expression_type(
        item.context_expr.func.value,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.value.name == "path2"
    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(item.context_expr.args[0], LiteralValue)
    assert argument.value == "r"
    assert item.context_expr.keywords == ()

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "file2"

    assert len(result.body) == 1
    statement = result.body[0]
    assert statement.kind == StatementKind.RETURN
    assert isinstance(statement, ReturnStatementAnalysis)


def test_with_without_as(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "with_without_as")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.is_async is False
    assert result.type_comment is None
    assert len(result.items) == 1

    item = result.items[0]

    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert item.context_expr.func.attribute == "open"

    item.context_expr.func.value = assert_expression_type(
        item.context_expr.func.value,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.value.name == "path"

    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(item.context_expr.args[0], LiteralValue)
    assert argument.value == "r"
    assert item.context_expr.keywords == ()

    assert isinstance(item.optional_vars, NoneExpressionAnalysis)

    assert len(result.body) == 1
    assert result.body[0].kind == StatementKind.PASS


def test_nested_with(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "nested_with")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.is_async is False
    assert result.type_comment is None
    assert len(result.items) == 1

    item = result.items[0]
    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert item.context_expr.func.attribute == "open"
    item.context_expr.func.value = assert_expression_type(
        item.context_expr.func.value,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.value.name == "path1"

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "file1"

    assert len(result.body) == 1

    nested = result.body[0]
    assert nested.kind == StatementKind.WITH
    assert isinstance(nested, WithStatementAnalysis)

    assert nested.type_comment is None
    assert len(nested.items) == 1

    nested_item = nested.items[0]

    nested_item.context_expr = assert_expression_type(
        nested_item.context_expr,
        CallExpressionAnalysis,
    )
    nested_item.context_expr.func = assert_expression_type(
        nested_item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert nested_item.context_expr.func.attribute == "open"
    nested_item.context_expr.func.value = assert_expression_type(
        nested_item.context_expr.func.value,
        NameExpressionAnalysis,
    )
    assert nested_item.context_expr.func.value.name == "path2"

    nested_item.optional_vars = assert_expression_type(
        nested_item.optional_vars,
        NameExpressionAnalysis,
    )
    assert nested_item.optional_vars.name == "file2"

    assert len(nested.body) == 1
    statement = nested.body[0]
    assert statement.kind == StatementKind.RETURN
    assert isinstance(statement, ReturnStatementAnalysis)


def test_with_multiple_statements(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "with_multiple_statements")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.is_async is False
    assert result.type_comment is None
    assert len(result.items) == 1

    item = result.items[0]

    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        AttributeExpressionAnalysis,
    )
    assert item.context_expr.func.attribute == "open"

    item.context_expr.func.value = assert_expression_type(
        item.context_expr.func.value,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.value.name == "path"

    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(item.context_expr.args[0], LiteralValue)
    assert argument.value == "r"
    assert item.context_expr.keywords == ()

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "file"

    assert len(result.body) == 3

    statement = result.body[0]
    assert statement.kind == StatementKind.ASSIGN
    assert isinstance(statement, AssignStatementAnalysis)
    first_assignment_target = assert_expression_type(
        statement.targets[0],
        NameExpressionAnalysis,
    )
    assert first_assignment_target.name == "content"
    statement.value = assert_expression_type(
        statement.value,
        CallExpressionAnalysis,
    )

    statement = result.body[1]
    assert statement.kind == StatementKind.ASSIGN
    assert isinstance(statement, AssignStatementAnalysis)
    first_assignment_target = assert_expression_type(
        statement.targets[0],
        NameExpressionAnalysis,
    )
    assert first_assignment_target.name == "content"
    statement.value = assert_expression_type(
        statement.value,
        CallExpressionAnalysis,
    )
    statement.value.func = assert_expression_type(
        statement.value.func,
        AttributeExpressionAnalysis,
    )
    assert statement.value.func.attribute == "strip"

    statement = result.body[2]
    assert statement.kind == StatementKind.RETURN
    assert isinstance(statement, ReturnStatementAnalysis)
    statement.value = assert_expression_type(
        statement.value,
        NameExpressionAnalysis,
    )
    assert statement.value.name == "content"


def test_simple_async_with(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "simple_async_with")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.type_comment is None
    assert result.is_async is True

    assert len(result.items) == 1
    item = result.items[0]

    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.name == "open_async"

    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(
        item.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert argument.name == "path"

    assert item.context_expr.keywords == ()

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "content"

    assert len(result.body) == 1
    statement = result.body[0]

    assert statement.kind == StatementKind.RETURN
    assert isinstance(statement, ReturnStatementAnalysis)

    statement.value = assert_expression_type(
        statement.value,
        NameExpressionAnalysis,
    )
    assert statement.value.name == "content"


def test_async_with_multiple(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "async_with_multiple")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.type_comment is None
    assert result.is_async is True

    assert len(result.items) == 2

    item1 = result.items[0]
    item1.context_expr = assert_expression_type(
        item1.context_expr,
        CallExpressionAnalysis,
    )
    item1.context_expr.func = assert_expression_type(
        item1.context_expr.func,
        NameExpressionAnalysis,
    )
    assert item1.context_expr.func.name == "open_async"

    assert len(item1.context_expr.args) == 1
    argument1 = assert_expression_type(
        item1.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert argument1.name == "path1"
    assert item1.context_expr.keywords == ()

    item1.optional_vars = assert_expression_type(
        item1.optional_vars,
        NameExpressionAnalysis,
    )
    assert item1.optional_vars.name == "content1"

    item2 = result.items[1]
    item2.context_expr = assert_expression_type(
        item2.context_expr,
        CallExpressionAnalysis,
    )
    item2.context_expr.func = assert_expression_type(
        item2.context_expr.func,
        NameExpressionAnalysis,
    )
    assert item2.context_expr.func.name == "open_async"

    assert len(item2.context_expr.args) == 1
    argument2 = assert_expression_type(
        item2.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert argument2.name == "path2"
    assert item2.context_expr.keywords == ()

    item2.optional_vars = assert_expression_type(
        item2.optional_vars,
        NameExpressionAnalysis,
    )
    assert item2.optional_vars.name == "content2"

    assert len(result.body) == 1
    statement = result.body[0]

    assert statement.kind == StatementKind.RETURN
    assert isinstance(statement, ReturnStatementAnalysis)

    statement.value = assert_expression_type(
        statement.value,
        BinOpExpressionAnalysis,
    )
    assert statement.value.op == BinaryOperator.ADD

    statement.value.left = assert_expression_type(
        statement.value.left,
        NameExpressionAnalysis,
    )
    assert statement.value.left.name == "content1"

    statement.value.right = assert_expression_type(
        statement.value.right,
        NameExpressionAnalysis,
    )
    assert statement.value.right.name == "content2"


def test_async_with_without_as(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "async_with_without_as")

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.type_comment is None
    assert result.is_async is True

    assert len(result.items) == 1
    item = result.items[0]

    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.name == "open_async"

    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(
        item.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert argument.name == "path"

    assert item.context_expr.keywords == ()

    assert isinstance(item.optional_vars, NoneExpressionAnalysis)

    assert len(result.body) == 1
    statement = result.body[0]

    assert statement.kind == StatementKind.PASS


def test_nested_async_with(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(context, "nested_async_with")

    assert len(results) == 1
    outer = results[0]

    assert outer.kind == StatementKind.WITH
    assert outer.type_comment is None
    assert outer.is_async is True
    assert len(outer.items) == 1

    outer_item = outer.items[0]
    outer_item.context_expr = assert_expression_type(
        outer_item.context_expr,
        CallExpressionAnalysis,
    )
    outer_item.context_expr.func = assert_expression_type(
        outer_item.context_expr.func,
        NameExpressionAnalysis,
    )
    assert outer_item.context_expr.func.name == "open_async"

    assert len(outer_item.context_expr.args) == 1
    outer_argument = assert_expression_type(
        outer_item.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert outer_argument.name == "path1"
    assert outer_item.context_expr.keywords == ()

    outer_item.optional_vars = assert_expression_type(
        outer_item.optional_vars,
        NameExpressionAnalysis,
    )
    assert outer_item.optional_vars.name == "content1"

    assert len(outer.body) == 1
    inner = outer.body[0]
    assert isinstance(inner, WithStatementAnalysis)

    assert inner.kind == StatementKind.WITH
    assert inner.type_comment is None
    assert inner.is_async is True
    assert len(inner.items) == 1

    inner_item = inner.items[0]
    inner_item.context_expr = assert_expression_type(
        inner_item.context_expr,
        CallExpressionAnalysis,
    )
    inner_item.context_expr.func = assert_expression_type(
        inner_item.context_expr.func,
        NameExpressionAnalysis,
    )
    assert inner_item.context_expr.func.name == "open_async"

    assert len(inner_item.context_expr.args) == 1
    inner_argument = assert_expression_type(
        inner_item.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert inner_argument.name == "path2"
    assert inner_item.context_expr.keywords == ()

    inner_item.optional_vars = assert_expression_type(
        inner_item.optional_vars,
        NameExpressionAnalysis,
    )
    assert inner_item.optional_vars.name == "content2"

    assert len(inner.body) == 1
    statement = inner.body[0]
    assert isinstance(statement, ReturnStatementAnalysis)
    assert statement.kind == StatementKind.RETURN

    statement.value = assert_expression_type(
        statement.value,
        BinOpExpressionAnalysis,
    )
    assert statement.value.op == BinaryOperator.ADD

    statement.value.left = assert_expression_type(
        statement.value.left,
        NameExpressionAnalysis,
    )
    assert statement.value.left.name == "content1"

    statement.value.right = assert_expression_type(
        statement.value.right,
        NameExpressionAnalysis,
    )
    assert statement.value.right.name == "content2"


def test_async_with_multiple_statements(
    context: SymbolContext,
) -> None:
    results = analyze_with_functions(
        context,
        "async_with_multiple_statements",
    )

    assert len(results) == 1
    result = results[0]

    assert result.kind == StatementKind.WITH
    assert result.type_comment is None
    assert result.is_async is True

    assert len(result.items) == 1
    item = result.items[0]

    item.context_expr = assert_expression_type(
        item.context_expr,
        CallExpressionAnalysis,
    )
    item.context_expr.func = assert_expression_type(
        item.context_expr.func,
        NameExpressionAnalysis,
    )
    assert item.context_expr.func.name == "open_async"

    assert len(item.context_expr.args) == 1
    argument = assert_expression_type(
        item.context_expr.args[0],
        NameExpressionAnalysis,
    )
    assert argument.name == "path"
    assert item.context_expr.keywords == ()

    item.optional_vars = assert_expression_type(
        item.optional_vars,
        NameExpressionAnalysis,
    )
    assert item.optional_vars.name == "content"

    assert len(result.body) == 3

    first_statement = result.body[0]
    assert isinstance(first_statement, AssignStatementAnalysis)
    assert first_statement.kind == StatementKind.ASSIGN
    assert len(first_statement.targets) == 1

    first_target = assert_expression_type(
        first_statement.targets[0],
        NameExpressionAnalysis,
    )
    assert first_target.name == "result"

    first_value = assert_expression_type(
        first_statement.value,
        CallExpressionAnalysis,
    )
    first_value.func = assert_expression_type(
        first_value.func,
        AttributeExpressionAnalysis,
    )
    assert first_value.func.attribute == "strip"
    first_value.func.value = assert_expression_type(
        first_value.func.value,
        NameExpressionAnalysis,
    )
    assert first_value.func.value.name == "content"
    assert first_value.args == ()
    assert first_value.keywords == ()

    second_statement = result.body[1]
    assert isinstance(second_statement, AssignStatementAnalysis)
    assert second_statement.kind == StatementKind.ASSIGN
    assert len(second_statement.targets) == 1

    second_target = assert_expression_type(
        second_statement.targets[0],
        NameExpressionAnalysis,
    )
    assert second_target.name == "result"

    second_value = assert_expression_type(
        second_statement.value,
        CallExpressionAnalysis,
    )
    second_value.func = assert_expression_type(
        second_value.func,
        AttributeExpressionAnalysis,
    )
    assert second_value.func.attribute == "lower"
    second_value.func.value = assert_expression_type(
        second_value.func.value,
        NameExpressionAnalysis,
    )
    assert second_value.func.value.name == "result"
    assert second_value.args == ()
    assert second_value.keywords == ()

    third_statement = result.body[2]
    assert isinstance(third_statement, ReturnStatementAnalysis)
    assert third_statement.kind == StatementKind.RETURN

    third_statement.value = assert_expression_type(
        third_statement.value,
        NameExpressionAnalysis,
    )
    assert third_statement.value.name == "result"
