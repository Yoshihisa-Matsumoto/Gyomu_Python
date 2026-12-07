from gyomu_python_analysis.resolve.reference import (
    resolve_declaration_identity,
    resolve_reference,
)
from gyomu_schema.schemas.config.test.model_defaults import (
    Argument,
    Arguments,
    AttributeParameter,
    CallParameter,
    DictEntry,
    DictParameter,
    KeywordArgument,
    LambdaParameter,
    ListParameter,
    LiteralParameter,
    NameParameter,
    NoneParameter,
    Parameter,
    TupleParameter,
)
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.type.expression import (
    ArgumentAnalysis,
    ArgumentsAnalysis,
    AttributeExpressionAnalysis,
    CallExpressionAnalysis,
    DictionaryExpressionAnalysis,
    ExpressionAnalysis,
    KeywordAnalysis,
    LambdaExpressionAnalysis,
    ListExpressionAnalysis,
    NameExpressionAnalysis,
    NoneExpressionAnalysis,
    TupleExpressionAnalysis,
)
from gyomu_schema.schemas.python.type.structure import (
    LiteralValue,
)
from gyomu_schema.schemas.python.types import DeclarationIdentity


def build_parameter_from_expression(
    expression: ExpressionAnalysis, module: ModuleAnalysis
) -> Parameter:
    """Builds a parameter model from an expression analysis object.

    Args:
        expression (ExpressionAnalysis): Expression analysis object to convert
        module (ModuleAnalysis): Module analysis context

    Returns:
        Parameter: Constructed Parameter instance
    """
    if isinstance(expression, LiteralValue):
        return LiteralParameter(value=expression.value)
    if isinstance(expression, NoneExpressionAnalysis):
        return NoneParameter()
    if isinstance(expression, NameExpressionAnalysis):
        return _build_name_parameter(expression, module)
    if isinstance(expression, CallExpressionAnalysis):
        return _build_call_parameter(expression, module)
    if isinstance(expression, ListExpressionAnalysis):
        return _build_list_parameter(expression, module)
    if isinstance(expression, TupleExpressionAnalysis):
        return _build_tuple_parameter(expression, module)
    if isinstance(expression, DictionaryExpressionAnalysis):
        return _build_dict_parameter(expression, module)
    if isinstance(expression, AttributeExpressionAnalysis):
        return _build_attribute_parameter(expression, module)
    if isinstance(expression, LambdaExpressionAnalysis):
        return _build_lambda_parameter(expression, module)
    raise NotImplementedError(
        f"Unsupported parameter type: {type(expression).__name__}"
    )


def _build_name_parameter(
    expression: NameExpressionAnalysis, module: ModuleAnalysis
) -> NameParameter:
    """Builds a name parameter model from a name expression analysis.

    Args:
        expression (NameExpressionAnalysis): Name expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        NameParameter: Constructed NameParameter instance
    """
    reference = resolve_reference(reference_name=expression.name, module=module)
    return NameParameter(
        name=expression.name,
        symbol_id=reference.symbol_id
        if reference is not None and reference.symbol_id is not None
        else None,
    )


def _build_argument(arg: ArgumentAnalysis, module: ModuleAnalysis) -> Argument:
    """Builds an argument model from an argument analysis object.

    Args:
        arg (ArgumentAnalysis): Argument analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        Argument: Constructed Argument instance
    """
    return Argument(
        arg=arg.arg,
        annotation=build_parameter_from_expression(
            expression=arg.annotation, module=module
        ),
    )


def _build_arguments(args: ArgumentsAnalysis, module: ModuleAnalysis) -> Arguments:
    """Builds an arguments collection model from an arguments analysis object.

    Args:
        args (ArgumentsAnalysis): Arguments analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        Arguments: Constructed Arguments instance
    """

    return Arguments(
        posonlyargs=tuple(_build_argument(arg, module) for arg in args.posonlyargs),
        args=tuple(_build_argument(arg, module) for arg in args.args),
        vararg=_build_argument(args.vararg, module)
        if args.vararg is not None
        else None,
        kwonlyargs=tuple(_build_argument(arg, module) for arg in args.kwonlyargs),
        kw_defaults=tuple(
            build_parameter_from_expression(default, module)
            for default in args.kw_defaults
        ),
        kwarg=_build_argument(args.kwarg, module) if args.kwarg is not None else None,
        defaults=tuple(
            build_parameter_from_expression(default, module)
            for default in args.defaults
        ),
    )


def _build_lambda_parameter(
    expression: LambdaExpressionAnalysis, module: ModuleAnalysis
) -> LambdaParameter:
    """Builds a lambda parameter model from a lambda expression analysis.

    Args:
        expression (LambdaExpressionAnalysis): Lambda expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        LambdaParameter: Constructed LambdaParameter instance
    """
    body = build_parameter_from_expression(expression=expression.body, module=module)
    args = _build_arguments(expression.args, module)
    return LambdaParameter(body=body, args=args)


def _build_attribute_parameter(
    expression: AttributeExpressionAnalysis, module: ModuleAnalysis
) -> AttributeParameter:
    """Builds an attribute parameter model from an attribute expression analysis.

    Args:
        expression (AttributeExpressionAnalysis): Attribute expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        AttributeParameter: Constructed AttributeParameter instance
    """
    value_parameter = build_parameter_from_expression(
        expression=expression.value, module=module
    )

    return AttributeParameter(value=value_parameter, attribute=expression.attribute)


def _build_dict_parameter(
    expression: DictionaryExpressionAnalysis, module: ModuleAnalysis
) -> DictParameter:
    """Builds a dictionary parameter model from a dictionary expression analysis.

    Args:
        expression (DictionaryExpressionAnalysis): Dictionary expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        DictParameter: Constructed DictParameter instance
    """
    entries = tuple(
        DictEntry(
            key=build_parameter_from_expression(entry.key, module),
            value=build_parameter_from_expression(entry.value, module),
        )
        for entry in expression.entries
    )
    return DictParameter(entries=entries)


def _build_tuple_parameter(
    expression: TupleExpressionAnalysis, module: ModuleAnalysis
) -> TupleParameter:
    """Builds a tuple parameter model from a tuple expression analysis.

    Args:
        expression (TupleExpressionAnalysis): Tuple expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        TupleParameter: Constructed TupleParameter instance
    """
    return TupleParameter(
        elements=tuple(
            build_parameter_from_expression(element, module)
            for element in expression.elements
        )
    )


def _build_list_parameter(
    array: ListExpressionAnalysis, module: ModuleAnalysis
) -> ListParameter:
    """Builds a list parameter model from a list expression analysis.

    Args:
        array (ListExpressionAnalysis): List expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        ListParameter: Constructed ListParameter instance
    """
    return ListParameter(
        elements=tuple(
            build_parameter_from_expression(element, module)
            for element in array.elements
        )
    )


def _build_kwarg(keyword: KeywordAnalysis, module: ModuleAnalysis) -> KeywordArgument:
    """Builds a keyword argument model from a keyword analysis object.

    Args:
        keyword (KeywordAnalysis): Keyword analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        KeywordArgument: Constructed KeywordArgument instance
    """
    assert keyword.arg
    return KeywordArgument(
        name=keyword.arg,
        value=build_parameter_from_expression(expression=keyword.value, module=module),
    )


def _build_call_parameter(
    call: CallExpressionAnalysis, module: ModuleAnalysis
) -> CallParameter:
    """Builds a call parameter model from a call expression analysis.

    Args:
        call (CallExpressionAnalysis): Call expression analysis object
        module (ModuleAnalysis): Module analysis context

    Returns:
        CallParameter: Constructed CallParameter instance
    """
    callable_identity: DeclarationIdentity | None = None
    if isinstance(call.func, NameExpressionAnalysis):
        callable_identity = resolve_declaration_identity(
            reference_name=call.func.name, module=module
        )
    if isinstance(call.func, AttributeExpressionAnalysis):
        attribute = call.func

        assert isinstance(attribute.value, NameExpressionAnalysis)
        callable_identity = resolve_declaration_identity(
            reference_name=attribute.value.name,
            module=module,
            internal_attribute=call.func.attribute,
        )

    assert callable_identity is not None

    args = tuple(
        build_parameter_from_expression(expression=arg, module=module)
        for arg in call.args
    )
    kwargs = tuple(
        _build_kwarg(keyword=keyword, module=module) for keyword in call.keywords
    )

    return CallParameter(callable_identity=callable_identity, args=args, kwargs=kwargs)
