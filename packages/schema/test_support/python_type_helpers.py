from collections.abc import Sequence
from typing import Literal

from gyomu_schema.schemas.python.type.expression import (
    AnnotationAssignStatementAnalysis,
    ArgumentAnalysis,
    ArgumentsAnalysis,
    AssertStatementAnalysis,
    AssignStatementAnalysis,
    AstAlias,
    AttributeExpressionAnalysis,
    AugAssignStatementAnalysis,
    AwaitExpressionAnalysis,
    BinaryOperator,
    BinOpExpressionAnalysis,
    BoolOperator,
    BoolOpExpressionAnalysis,
    BreakStatementAnalysis,
    CallExpressionAnalysis,
    ClassStatementAnalysis,
    CompareExpressionAnalysis,
    ComparehensionAnalysis,
    CompareOperator,
    ComprehensionAnalysis,
    ContinueStatementAnalysis,
    DeleteStatementAnalysis,
    DictionaryCompareExpressionAnalysis,
    DictionaryEntryAnalysis,
    DictionaryExpressionAnalysis,
    EllipsisExpressionAnalysis,
    ExceptionStatementAnalysis,
    ExpressionAnalysis,
    ExpressionKind,
    ExpressionStatementAnalysis,
    FormattedConversion,
    FormattedValueExpressionAnalysis,
    ForStatementAnalysis,
    FunctionDefStatementAnalysis,
    GeneratorExpressionAnalysis,
    GlobalStatementAnalysis,
    IfExpressionAnalysis,
    IfStatementAnalysis,
    ImportFromStatementAnalysis,
    ImportStatementAnalysis,
    JoinedStrExpressionAnalysis,
    KeywordAnalysis,
    LambdaExpressionAnalysis,
    ListCompareExpressionAnalysis,
    ListExpressionAnalysis,
    MatchAs,
    MatchCaseAnalysis,
    MatchClass,
    MatchMapping,
    MatchOr,
    MatchSequence,
    MatchSingleton,
    MatchStar,
    MatchStatementAnalysis,
    MatchValue,
    NamedExpressionAnalysis,
    NameExpressionAnalysis,
    NoneExpressionAnalysis,
    NonLocalStatementAnalysis,
    ParamSpecAnalysis,
    PassStatementAnalysis,
    PatternAnalysis,
    RaiseStatementAnalysis,
    ReturnStatementAnalysis,
    SetCompareExpressionAnalysis,
    SetExpressionAnalysis,
    SliceExpressionAnalysis,
    StarredExpressionAnalysis,
    StatementAnalysis,
    StatementKind,
    SubscriptExpressionAnalysis,
    TryStatementAnalysis,
    TupleExpressionAnalysis,
    TypeParameter,
    TypeVarAnalysis,
    TypeVarTupleAnalysis,
    UnaryOperator,
    UnaryOpExpressionAnalysis,
    UnknownExpressionAnalysis,
    UnknownStatementAnalysis,
    WhileStatementAnalysis,
    WithItemAnalysis,
    WithStatementAnalysis,
    YieldExpressionAnalysis,
    YieldFromExpressionAnalysis,
)
from gyomu_schema.schemas.python.type.structure import (
    EllipsisStructureAnalysis,
    LiteralValue,
    NameStructureAnalysis,
    NoneStructureAnalysis,
    TypeStructureKind,
    UnknownStructureAnalysis,
)
from gyomu_schema.schemas.python.type.type_analysis import (
    ArrayStructureAnalysis,
    AttributeStructureAnalysis,
    CallableStructureAnalysis,
    CallStructureAnalysis,
    DictionaryStructureAnalysis,
    GenericsStructureAnalysis,
    KeywordStructureAnalysis,
    LiteralStructureAnalysis,
    SetStructureAnalysis,
    StructureAnalysis,
    TupleStructureAnalysis,
    TypeAnalysis,
    TypeExpression,
    UnionStructureAnalysis,
)


def create_literal_value(
    value: str | bytes | bool | int | float | complex = "test",
) -> LiteralValue:
    return LiteralValue(
        value=value,
    )


def create_name_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.NAME,
    name: str = "name",
) -> NameStructureAnalysis:
    return NameStructureAnalysis(
        kind=kind,
        name=name,
    )


def create_none_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.ATTRIBUTE,
) -> NoneStructureAnalysis:
    return NoneStructureAnalysis(
        kind=kind,
    )


def create_type_analysis(
    text: str = "test",
    structure: StructureAnalysis | None = None,
) -> TypeAnalysis:
    return TypeAnalysis(
        text=text,
        structure=structure,
    )


def create_union_structure_analysis(
    kind: Literal[TypeStructureKind.UNION] = TypeStructureKind.UNION,
    types: tuple[TypeExpression, ...] = (create_name_structure_analysis(),),
) -> UnionStructureAnalysis:
    return UnionStructureAnalysis(
        kind=kind,
        types=types,
    )


def create_attribute_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.ATTRIBUTE,
    values: tuple[TypeExpression, ...] = (create_name_structure_analysis(),),
) -> AttributeStructureAnalysis:
    return AttributeStructureAnalysis(
        kind=kind,
        values=values,
    )


def create_tuple_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.TUPLE,
    elements: Sequence[TypeExpression] = (create_name_structure_analysis(),),
    variable_length: bool = False,
) -> TupleStructureAnalysis:
    return TupleStructureAnalysis(
        kind=kind,
        elements=elements,
        variable_length=variable_length,
    )


def create_set_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.SET,
    element_type: TypeExpression = create_name_structure_analysis(),
) -> SetStructureAnalysis:
    return SetStructureAnalysis(
        kind=kind,
        element_type=element_type,
    )


def create_literal_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.LITERAL,
    value: TypeExpression = create_name_structure_analysis(),
) -> LiteralStructureAnalysis:
    return LiteralStructureAnalysis(
        kind=kind,
        value=value,
    )


def create_unknown_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.UNKNOWN,
) -> UnknownStructureAnalysis:
    return UnknownStructureAnalysis(
        kind=kind,
    )


def create_array_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.ARRAY,
    element: TypeExpression = create_name_structure_analysis(),
) -> ArrayStructureAnalysis:
    return ArrayStructureAnalysis(
        kind=kind,
        element=element,
    )


def create_dictionary_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.DICTIONARY,
    keys: TypeExpression | None = None,
    values: TypeExpression | None = None,
) -> DictionaryStructureAnalysis:
    return DictionaryStructureAnalysis(
        kind=kind,
        keys=keys,
        values=values,
    )


def create_callable_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.CALLABLE,
    parameters: tuple[TypeExpression, ...] | None = None,
    return_type: TypeExpression = create_name_structure_analysis(),
) -> CallableStructureAnalysis:
    return CallableStructureAnalysis(
        kind=kind,
        parameters=parameters,
        return_type=return_type,
    )


def create_ellipsis_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.ELLIPSIS,
) -> EllipsisStructureAnalysis:
    return EllipsisStructureAnalysis(
        kind=kind,
    )


def create_call_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.CALL,
    function: StructureAnalysis = create_name_structure_analysis(),
    arguments: tuple[TypeExpression, ...] = (create_name_structure_analysis(),),
) -> CallStructureAnalysis:
    return CallStructureAnalysis(
        kind=kind,
        function=function,
        arguments=arguments,
    )


def create_generics_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.GENERIC,
    base: TypeExpression = create_name_structure_analysis(),
    parameters: tuple[TypeExpression, ...] = (create_name_structure_analysis(),),
) -> GenericsStructureAnalysis:
    return GenericsStructureAnalysis(
        kind=kind,
        base=base,
        parameters=parameters,
    )


def create_keyword_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.KEYWORD,
    name: str = "param",
    value: TypeExpression = create_name_structure_analysis(),
) -> KeywordStructureAnalysis:
    return KeywordStructureAnalysis(
        kind=kind,
        name=name,
        value=value,
    )


STRUCTURE_FACTORIES: dict[type, StructureAnalysis] = {
    NameStructureAnalysis: create_name_structure_analysis(),
    NoneStructureAnalysis: create_none_structure_analysis(),
    UnionStructureAnalysis: create_union_structure_analysis(),
    AttributeStructureAnalysis: create_attribute_structure_analysis(),
    TupleStructureAnalysis: create_tuple_structure_analysis(),
    GenericsStructureAnalysis: create_generics_structure_analysis(),
    LiteralStructureAnalysis: create_literal_structure_analysis(),
    ArrayStructureAnalysis: create_array_structure_analysis(),
    DictionaryStructureAnalysis: create_dictionary_structure_analysis(),
    CallableStructureAnalysis: create_callable_structure_analysis(),
    UnknownStructureAnalysis: create_unknown_structure_analysis(),
    SetStructureAnalysis: create_set_structure_analysis(),
    KeywordStructureAnalysis: create_keyword_structure_analysis(),
    CallStructureAnalysis: create_call_structure_analysis(),
    EllipsisStructureAnalysis: create_ellipsis_structure_analysis(),
}


def create_unknown_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
) -> UnknownExpressionAnalysis:
    return UnknownExpressionAnalysis(
        kind=kind,
    )


def create_none_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
) -> NoneExpressionAnalysis:
    return NoneExpressionAnalysis(
        kind=kind,
    )


def create_name_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    name: str = "test",
) -> NameExpressionAnalysis:
    return NameExpressionAnalysis(
        kind=kind,
        name=name,
    )


def create_ellipsis_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
) -> EllipsisExpressionAnalysis:
    return EllipsisExpressionAnalysis(
        kind=kind,
    )


def create_named_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    target: NameExpressionAnalysis = create_name_expression_analysis(),
    value: ExpressionAnalysis = create_literal_value("test"),
) -> NamedExpressionAnalysis:
    return NamedExpressionAnalysis(
        kind=kind,
        target=target,
        value=value,
    )


def create_starred_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> StarredExpressionAnalysis:
    return StarredExpressionAnalysis(
        kind=kind,
        value=value,
    )


def create_keyword_analysis(
    arg: str | None = None,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> KeywordAnalysis:
    return KeywordAnalysis(
        arg=arg,
        value=value,
    )


def create_comparehension_analysis(
    target: ExpressionAnalysis = create_literal_value("test"),
    iter: ExpressionAnalysis = create_literal_value("test"),
    ifs: tuple[ExpressionAnalysis, ...] = (),
    is_async: bool = False,
) -> ComparehensionAnalysis:
    return ComparehensionAnalysis(
        target=target,
        iter=iter,
        ifs=ifs,
        is_async=is_async,
    )


def create_list_compare_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    element: ExpressionAnalysis = create_literal_value("test"),
    generators: tuple[ComparehensionAnalysis, ...] = (),
) -> ListCompareExpressionAnalysis:
    return ListCompareExpressionAnalysis(
        kind=kind,
        element=element,
        generators=generators,
    )


def create_dictionary_compare_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    key: ExpressionAnalysis = create_literal_value("test"),
    value: ExpressionAnalysis = create_literal_value("test"),
    generators: tuple[ComparehensionAnalysis, ...] = (),
) -> DictionaryCompareExpressionAnalysis:
    return DictionaryCompareExpressionAnalysis(
        kind=kind,
        key=key,
        value=value,
        generators=generators,
    )


def create_set_compare_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    elt: ExpressionAnalysis = create_literal_value("test"),
    generators: tuple[ComparehensionAnalysis, ...] = (),
) -> SetCompareExpressionAnalysis:
    return SetCompareExpressionAnalysis(
        kind=kind,
        elt=elt,
        generators=generators,
    )


def create_compare_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    left: ExpressionAnalysis = create_literal_value("test"),
    ops: tuple[CompareOperator, ...] = (),
    comparators: tuple[ExpressionAnalysis, ...] = (),
) -> CompareExpressionAnalysis:
    return CompareExpressionAnalysis(
        kind=kind,
        left=left,
        ops=ops,
        comparators=comparators,
    )


def create_formatted_value_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
    conversion: FormattedConversion = FormattedConversion.ASCII,
    format_spec: ExpressionAnalysis = create_literal_value("test"),
) -> FormattedValueExpressionAnalysis:
    return FormattedValueExpressionAnalysis(
        kind=kind,
        value=value,
        conversion=conversion,
        format_spec=format_spec,
    )


def create_subscript_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
    slice: ExpressionAnalysis = create_literal_value("test"),
) -> SubscriptExpressionAnalysis:
    return SubscriptExpressionAnalysis(
        kind=kind,
        value=value,
        slice=slice,
    )


def create_await_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> AwaitExpressionAnalysis:
    return AwaitExpressionAnalysis(
        kind=kind,
        value=value,
    )


def create_unary_op_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    op: UnaryOperator = UnaryOperator.U_ADD,
    operand: ExpressionAnalysis = create_literal_value("test"),
) -> UnaryOpExpressionAnalysis:
    return UnaryOpExpressionAnalysis(
        kind=kind,
        op=op,
        operand=operand,
    )


def create_bool_op_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    op: BoolOperator = BoolOperator.AND,
    values: tuple[ExpressionAnalysis, ...] = (),
) -> BoolOpExpressionAnalysis:
    return BoolOpExpressionAnalysis(
        kind=kind,
        op=op,
        values=values,
    )


def create_bin_op_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    left: ExpressionAnalysis = create_literal_value("test"),
    op: BinaryOperator = BinaryOperator.ADD,
    right: ExpressionAnalysis = create_literal_value("test"),
) -> BinOpExpressionAnalysis:
    return BinOpExpressionAnalysis(
        kind=kind,
        left=left,
        op=op,
        right=right,
    )


def create_joined_str_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    values: tuple[ExpressionAnalysis, ...] = (),
) -> JoinedStrExpressionAnalysis:
    return JoinedStrExpressionAnalysis(
        kind=kind,
        values=values,
    )


def create_attribute_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
    attribute: str = "test",
) -> AttributeExpressionAnalysis:
    return AttributeExpressionAnalysis(
        kind=kind,
        value=value,
        attribute=attribute,
    )


def create_tuple_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    elements: tuple[ExpressionAnalysis, ...] = (),
) -> TupleExpressionAnalysis:
    return TupleExpressionAnalysis(
        kind=kind,
        elements=elements,
    )


def create_list_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    elements: tuple[ExpressionAnalysis, ...] = (),
) -> ListExpressionAnalysis:
    return ListExpressionAnalysis(
        kind=kind,
        elements=elements,
    )


def create_dictionary_entry_analysis(
    key: ExpressionAnalysis = create_literal_value("test"),
    value: ExpressionAnalysis = create_literal_value("test"),
) -> DictionaryEntryAnalysis:
    return DictionaryEntryAnalysis(
        key=key,
        value=value,
    )


def create_dictionary_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    entries: tuple[DictionaryEntryAnalysis, ...] = (),
) -> DictionaryExpressionAnalysis:
    return DictionaryExpressionAnalysis(
        kind=kind,
        entries=entries,
    )


def create_set_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    elts: tuple[ExpressionAnalysis, ...] = (),
) -> SetExpressionAnalysis:
    return SetExpressionAnalysis(
        kind=kind,
        elts=elts,
    )


def create_call_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    func: ExpressionAnalysis = create_literal_value("test"),
    args: tuple[ExpressionAnalysis, ...] = (),
    keywords: tuple[KeywordAnalysis, ...] = (),
) -> CallExpressionAnalysis:
    return CallExpressionAnalysis(
        kind=kind,
        func=func,
        args=args,
        keywords=keywords,
    )


def create_argument_analysis(
    arg: str = "test",
    annotation: ExpressionAnalysis = create_literal_value("test"),
    type_comment: str | None = None,
) -> ArgumentAnalysis:
    return ArgumentAnalysis(
        arg=arg,
        annotation=annotation,
        type_comment=type_comment,
    )


def create_arguments_analysis(
    posonlyargs: tuple[ArgumentAnalysis, ...] = (),
    args: tuple[ArgumentAnalysis, ...] = (),
    vararg: ArgumentAnalysis | None = None,
    kwonlyargs: tuple[ArgumentAnalysis, ...] = (),
    kw_defaults: tuple[ExpressionAnalysis, ...] = (),
    kwarg: ArgumentAnalysis | None = None,
    defaults: tuple[ExpressionAnalysis, ...] = (),
) -> ArgumentsAnalysis:
    return ArgumentsAnalysis(
        posonlyargs=posonlyargs,
        args=args,
        vararg=vararg,
        kwonlyargs=kwonlyargs,
        kw_defaults=kw_defaults,
        kwarg=kwarg,
        defaults=defaults,
    )


def create_lambda_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    args: ArgumentsAnalysis = create_arguments_analysis(),
    body: ExpressionAnalysis = create_literal_value("test"),
) -> LambdaExpressionAnalysis:
    return LambdaExpressionAnalysis(
        kind=kind,
        args=args,
        body=body,
    )


def create_if_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    test: ExpressionAnalysis = create_literal_value("test"),
    body: ExpressionAnalysis = create_literal_value("test"),
    orelse: ExpressionAnalysis = create_literal_value("test"),
) -> IfExpressionAnalysis:
    return IfExpressionAnalysis(
        kind=kind,
        test=test,
        body=body,
        orelse=orelse,
    )


def create_yield_from_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> YieldFromExpressionAnalysis:
    return YieldFromExpressionAnalysis(
        kind=kind,
        value=value,
    )


def create_yield_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> YieldExpressionAnalysis:
    return YieldExpressionAnalysis(
        kind=kind,
        value=value,
    )


def create_comprehension_analysis(
    target: ExpressionAnalysis = create_literal_value("test"),
    iter: ExpressionAnalysis = create_literal_value("test"),
    ifs: tuple[ExpressionAnalysis, ...] = (),
    is_async: bool = False,
) -> ComprehensionAnalysis:
    return ComprehensionAnalysis(
        target=target,
        iter=iter,
        ifs=ifs,
        is_async=is_async,
    )


def create_generator_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    elt: ExpressionAnalysis = create_literal_value("test"),
    generators: tuple[ComprehensionAnalysis, ...] = (),
) -> GeneratorExpressionAnalysis:
    return GeneratorExpressionAnalysis(
        kind=kind,
        elt=elt,
        generators=generators,
    )


def create_slice_expression_analysis(
    kind: ExpressionKind = ExpressionKind.ATTRIBUTE,
    lower: ExpressionAnalysis = create_literal_value("test"),
    upper: ExpressionAnalysis = create_literal_value("test"),
    step: ExpressionAnalysis = create_literal_value("test"),
) -> SliceExpressionAnalysis:
    return SliceExpressionAnalysis(
        kind=kind,
        lower=lower,
        upper=upper,
        step=step,
    )


def create_global_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    names: tuple[str, ...] = (),
) -> GlobalStatementAnalysis:
    return GlobalStatementAnalysis(
        kind=kind,
        names=names,
    )


def create_non_local_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    names: tuple[str, ...] = (),
) -> NonLocalStatementAnalysis:
    return NonLocalStatementAnalysis(
        kind=kind,
        names=names,
    )


def create_annotation_assign_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    target: ExpressionAnalysis = create_literal_value("test"),
    annotation: ExpressionAnalysis = create_literal_value("test"),
    value: ExpressionAnalysis = create_literal_value("test"),
    simple: bool = False,
) -> AnnotationAssignStatementAnalysis:
    return AnnotationAssignStatementAnalysis(
        kind=kind,
        target=target,
        annotation=annotation,
        value=value,
        simple=simple,
    )


def create_raise_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    exc: ExpressionAnalysis = create_literal_value("test"),
    cause: ExpressionAnalysis = create_literal_value("test"),
) -> RaiseStatementAnalysis:
    return RaiseStatementAnalysis(
        kind=kind,
        exc=exc,
        cause=cause,
    )


def create_aug_assign_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    target: ExpressionAnalysis = create_literal_value("test"),
    op: BinaryOperator = BinaryOperator.ADD,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> AugAssignStatementAnalysis:
    return AugAssignStatementAnalysis(
        kind=kind,
        target=target,
        op=op,
        value=value,
    )


def create_delete_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    targets: tuple[ExpressionAnalysis, ...] = (),
) -> DeleteStatementAnalysis:
    return DeleteStatementAnalysis(
        kind=kind,
        targets=targets,
    )


def create_assign_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    targets: tuple[ExpressionAnalysis, ...] = (),
    value: ExpressionAnalysis = create_literal_value("test"),
) -> AssignStatementAnalysis:
    return AssignStatementAnalysis(
        kind=kind,
        targets=targets,
        value=value,
    )


def create_return_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> ReturnStatementAnalysis:
    return ReturnStatementAnalysis(
        kind=kind,
        value=value,
    )


def create_expression_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    value: ExpressionAnalysis = create_literal_value("test"),
) -> ExpressionStatementAnalysis:
    return ExpressionStatementAnalysis(
        kind=kind,
        value=value,
    )


def create_unknown_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
) -> UnknownStatementAnalysis:
    return UnknownStatementAnalysis(
        kind=kind,
    )


def create_pass_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
) -> PassStatementAnalysis:
    return PassStatementAnalysis(
        kind=kind,
    )


def create_continue_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
) -> ContinueStatementAnalysis:
    return ContinueStatementAnalysis(
        kind=kind,
    )


def create_break_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
) -> BreakStatementAnalysis:
    return BreakStatementAnalysis(
        kind=kind,
    )


def create_assert_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    test: ExpressionAnalysis = create_literal_value("test"),
    message: ExpressionAnalysis = create_literal_value("test"),
) -> AssertStatementAnalysis:
    return AssertStatementAnalysis(
        kind=kind,
        test=test,
        message=message,
    )


def create_type_var_analysis(
    name: str = "test",
    bound: ExpressionAnalysis = create_literal_value("test"),
    default_value: ExpressionAnalysis = create_literal_value("test"),
) -> TypeVarAnalysis:
    return TypeVarAnalysis(
        name=name,
        bound=bound,
        default_value=default_value,
    )


def create_param_spec_analysis(
    name: str = "test",
    default_value: ExpressionAnalysis = create_literal_value("test"),
) -> ParamSpecAnalysis:
    return ParamSpecAnalysis(
        name=name,
        default_value=default_value,
    )


def create_type_var_tuple_analysis(
    name: str = "test",
    default_value: ExpressionAnalysis = create_literal_value("test"),
) -> TypeVarTupleAnalysis:
    return TypeVarTupleAnalysis(
        name=name,
        default_value=default_value,
    )


def create_function_def_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    name: str = "test",
    args: ArgumentsAnalysis = create_arguments_analysis(),
    body: tuple[StatementAnalysis, ...] = (),
    decorator_list: tuple[ExpressionAnalysis, ...] = (),
    returns: ExpressionAnalysis = create_literal_value("test"),
    type_comment: str | None = None,
    type_params: tuple[TypeParameter, ...] = (),
    is_async: bool = False,
) -> FunctionDefStatementAnalysis:
    return FunctionDefStatementAnalysis(
        kind=kind,
        name=name,
        args=args,
        body=body,
        decorator_list=decorator_list,
        returns=returns,
        type_comment=type_comment,
        type_params=type_params,
        is_async=is_async,
    )


def create_match_value(
    value: ExpressionAnalysis = create_literal_value("test"),
) -> MatchValue:
    return MatchValue(
        value=value,
    )


def create_match_singleton(
    value: bool | None = None,
) -> MatchSingleton:
    return MatchSingleton(
        value=value,
    )


def create_match_sequence(
    patterns: tuple[PatternAnalysis, ...] = (),
) -> MatchSequence:
    return MatchSequence(
        patterns=patterns,
    )


def create_match_mapping(
    keys: tuple[ExpressionAnalysis, ...] = (),
    patterns: tuple[PatternAnalysis, ...] = (),
    rest: str | None = None,
) -> MatchMapping:
    return MatchMapping(
        keys=keys,
        patterns=patterns,
        rest=rest,
    )


def create_match_class(
    cls: ExpressionAnalysis = create_literal_value("test"),
    patterns: tuple[PatternAnalysis, ...] = (),
    kwd_attrs: tuple[str, ...] = (),
    kwd_patterns: tuple[PatternAnalysis, ...] = (),
) -> MatchClass:
    return MatchClass(
        cls=cls,
        patterns=patterns,
        kwd_attrs=kwd_attrs,
        kwd_patterns=kwd_patterns,
    )


def create_match_star(
    name: str | None = None,
) -> MatchStar:
    return MatchStar(
        name=name,
    )


def create_match_as(
    pattern: PatternAnalysis | None = None,
    name: str | None = None,
) -> MatchAs:
    return MatchAs(
        pattern=pattern,
        name=name,
    )


def create_match_or(
    patterns: tuple[PatternAnalysis, ...] = (),
) -> MatchOr:
    return MatchOr(
        patterns=patterns,
    )


def create_match_case_analysis(
    pattern: PatternAnalysis = MatchSingleton(value=None),
    guard: ExpressionAnalysis = create_literal_value("test"),
    body: tuple[StatementAnalysis, ...] = (),
) -> MatchCaseAnalysis:
    return MatchCaseAnalysis(
        pattern=pattern,
        guard=guard,
        body=body,
    )


def create_match_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    subject: ExpressionAnalysis = create_literal_value("test"),
    cases: tuple[MatchCaseAnalysis, ...] = (),
) -> MatchStatementAnalysis:
    return MatchStatementAnalysis(
        kind=kind,
        subject=subject,
        cases=cases,
    )


def create_for_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    target: ExpressionAnalysis = create_literal_value("test"),
    iter: ExpressionAnalysis = create_literal_value("test"),
    body: tuple[StatementAnalysis, ...] = (),
    orelse: tuple[StatementAnalysis, ...] = (),
    type_comment: str | None = None,
    is_async: bool = False,
) -> ForStatementAnalysis:
    return ForStatementAnalysis(
        kind=kind,
        target=target,
        iter=iter,
        body=body,
        orelse=orelse,
        type_comment=type_comment,
        is_async=is_async,
    )


def create_with_item_analysis(
    context_expr: ExpressionAnalysis = create_literal_value("test"),
    optional_vars: ExpressionAnalysis = create_literal_value("test"),
) -> WithItemAnalysis:
    return WithItemAnalysis(
        context_expr=context_expr,
        optional_vars=optional_vars,
    )


def create_with_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    items: tuple[WithItemAnalysis, ...] = (),
    body: tuple[StatementAnalysis, ...] = (),
    type_comment: str | None = None,
    is_async: bool = False,
) -> WithStatementAnalysis:
    return WithStatementAnalysis(
        kind=kind,
        items=items,
        body=body,
        type_comment=type_comment,
        is_async=is_async,
    )


def create_if_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    test: ExpressionAnalysis = create_literal_value("test"),
    body: tuple[StatementAnalysis, ...] = (),
    orelse: tuple[StatementAnalysis, ...] = (),
) -> IfStatementAnalysis:
    return IfStatementAnalysis(
        kind=kind,
        test=test,
        body=body,
        orelse=orelse,
    )


def create_while_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    test: ExpressionAnalysis = create_literal_value("test"),
    body: tuple[StatementAnalysis, ...] = (),
    orelse: tuple[StatementAnalysis, ...] = (),
) -> WhileStatementAnalysis:
    return WhileStatementAnalysis(
        kind=kind,
        test=test,
        body=body,
        orelse=orelse,
    )


def create_exception_statement_analysis(
    exception_type: ExpressionAnalysis = create_literal_value("test"),
    name: str | None = None,
    body: tuple[StatementAnalysis, ...] = (),
) -> ExceptionStatementAnalysis:
    return ExceptionStatementAnalysis(
        exception_type=exception_type,
        name=name,
        body=body,
    )


def create_try_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    body: tuple[StatementAnalysis, ...] = (),
    orelse: tuple[StatementAnalysis, ...] = (),
    finalbody: tuple[StatementAnalysis, ...] = (),
    handlers: tuple[ExceptionStatementAnalysis, ...] = (),
) -> TryStatementAnalysis:
    return TryStatementAnalysis(
        kind=kind,
        body=body,
        orelse=orelse,
        finalbody=finalbody,
        handlers=handlers,
    )


def create_class_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    name: str = "test",
    bases: tuple[ExpressionAnalysis, ...] = (),
    keywords: tuple[KeywordAnalysis, ...] = (),
    body: tuple[StatementAnalysis, ...] = (),
    decorator_list: tuple[ExpressionAnalysis, ...] = (),
    type_params: tuple[TypeParameter, ...] = (),
) -> ClassStatementAnalysis:
    return ClassStatementAnalysis(
        kind=kind,
        name=name,
        bases=bases,
        keywords=keywords,
        body=body,
        decorator_list=decorator_list,
        type_params=type_params,
    )


def create_ast_alias(
    name: str = "test",
    asname: str | None = None,
    lineno: int = 1,
    col_offset: int = 1,
    end_lineno: int | None = None,
    end_col_offset: int | None = None,
) -> AstAlias:
    return AstAlias(
        name=name,
        asname=asname,
        lineno=lineno,
        col_offset=col_offset,
        end_lineno=end_lineno,
        end_col_offset=end_col_offset,
    )


def create_import_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    names: tuple[AstAlias, ...] = (),
) -> ImportStatementAnalysis:
    return ImportStatementAnalysis(
        kind=kind,
        names=names,
    )


def create_import_from_statement_analysis(
    kind: StatementKind = StatementKind.ASSIGN,
    module: str | None = None,
    names: tuple[AstAlias, ...] = (),
    level: int = 1,
) -> ImportFromStatementAnalysis:
    return ImportFromStatementAnalysis(
        kind=kind,
        module=module,
        names=names,
        level=level,
    )
