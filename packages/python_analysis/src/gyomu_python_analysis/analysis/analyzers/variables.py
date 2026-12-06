import ast

from griffe import Attribute
from gyomu_schema.option.analysis import AnalysisOption
from gyomu_schema.schemas.python.import_analysis import ImportAnalysis
from gyomu_schema.schemas.python.pydantic import PydanticFieldAnalysis
from gyomu_schema.schemas.python.variable import VariableAnalysis

from gyomu_python_analysis.analysis.analyzers.ast.statement import (
    analyze_expression,
)
from gyomu_python_analysis.analysis.analyzers.ast.symbol import AstTargetSymbolType
from gyomu_python_analysis.analysis.analyzers.context import (
    SymbolContext,
)
from gyomu_python_analysis.analysis.analyzers.internal.common import build_symbol_common
from gyomu_python_analysis.analysis.analyzers.pydantic import (
    analyze_pydantic,
    get_pydantic_from_value_only,
)
from gyomu_python_analysis.analysis.analyzers.types import analyze_type


def analyze_variable(
    variable: Attribute,
    name: str,
    context: SymbolContext,
    ast_symbol: AstTargetSymbolType | None,
    imported: tuple[ImportAnalysis, ...],
    option: AnalysisOption | None = None,
) -> VariableAnalysis:
    """Analyze a variable attribute and return its analysis.

    Args:
        variable (Attribute): The attribute representing the variable to analyze.
        name (str): The name of the variable.
        context (SymbolContext): The symbol context for the analysis.
        ast_symbol (AstTargetSymbolType | None): Ast target symbol type for the
            variable.
        imported (tuple[ImportAnalysis, ...]): Tuple of imported symbols.
        option (AnalysisOption | None): Optional analysis options.

    Returns:
        VariableAnalysis: The resulting variable analysis.
    """
    variable_common = build_symbol_common(
        symbol=variable, name=name, context=context, option=option
    )
    type = analyze_type(variable.annotation, context, option)
    # value_expression = (
    #     analyze_type_expression(variable.annotation, context, option)
    #     if variable.annotation is not None
    #     else None
    # )
    # value_expression = (
    #     analyze_type_expression(variable.value, context, option=option)
    #     if variable.value is not None
    #     else None
    # )
    ast_value_expression = (
        analyze_expression(ast_symbol.value, context, option, False)
        if ast_symbol is not None and isinstance(ast_symbol, ast.Assign | ast.AnnAssign)
        else None
    )

    pydantic: PydanticFieldAnalysis | None = None
    # if field_types is not None:
    #     assumed_type = field_types[0]
    #     target_type = field_types[1]
    #     if not isinstance(assumed_type, LiteralValue):
    #         pydantic = analyze_pydantic(assumed_type, target_type)
    pydantic = (
        analyze_pydantic(type.structure, ast_value_expression, imported=imported)
        if type is not None
        and type.structure is not None
        and ast_value_expression is not None
        else None
    )
    if pydantic is None and ast_value_expression is not None:
        pydantic = get_pydantic_from_value_only(ast_value_expression, imported=imported)

    return VariableAnalysis(
        **variable_common,
        dependencies=tuple(),
        type=type,
        value_source=str(variable.value) if variable.value is not None else None,
        identity=context.declaration,
        value_expression=ast_value_expression,
        pydantic=pydantic,
    )
