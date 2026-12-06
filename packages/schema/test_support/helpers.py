from collections.abc import Mapping, Sequence
from datetime import date, datetime
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from gyomu_schema.config.config_loader_option import (
    BaseFileLoaderOption,
    EnvironmentLoaderOption,
    JsonLoaderOption,
    TomlLoaderOption,
    YamlLoaderOption,
)
from gyomu_schema.conversation.conversation import ConversationSchema
from gyomu_schema.conversation.message import (
    AiTextPart,
    MessagePart,
    MessageRole,
    MessageSchema,
)
from gyomu_schema.db.config import DbConfig
from gyomu_schema.error.ai import (
    AiError,
    AiErrorPhase,
    AiErrorResolution,
    AiFailResolution,
    AiFallbackResolution,
    AiOperation,
    AiRetryAfter,
    AiRetryExponential,
    AiRetryImmediate,
    AiRetryResolution,
    AiRetryStrategy,
)
from gyomu_schema.error.base import BaseError
from gyomu_schema.error.config import ConfigError, ConfigPhase, ConfigSource
from gyomu_schema.error.database import DatabaseError
from gyomu_schema.error.gyomu import GyomuError, GyomuErrorReason
from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.timeout import GyomuTimeoutError
from gyomu_schema.error.translation import TranslationError, TranslationPhase
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.gyomu.user import User
from gyomu_schema.logger.config import LoggerConfig, LogLevel
from gyomu_schema.market_holiday import MarketHoliday
from gyomu_schema.option.analysis import AnalysisDebugInfoOption, AnalysisOption
from gyomu_schema.option.concept import (
    ConceptActionOption,
    ConceptDebugInfoOption,
    ConceptOption,
)
from gyomu_schema.option.execution import ExecutionOption
from gyomu_schema.option.retry import RetryOption, RetryParameter
from gyomu_schema.option.update import (
    UpdateActionOption,
    UpdateDebugInfoOption,
    UpdateOption,
)
from gyomu_schema.parameter.parameter_master import (
    ParameterMaster,
    ParameterMasterBase,
    ParameterMasterCreate,
    ParameterMasterUpdate,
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
    ModelDefault,
    ModelDefaults,
    NameParameter,
    NoneParameter,
    PackageModelDefaults,
    Parameter,
    ParameterDefault,
    ParameterExpressionType,
    PrimitiveDefault,
    SymbolDefault,
    SymbolDefaults,
    TupleParameter,
)
from gyomu_schema.schemas.interaction.result import InteractionCancelled
from gyomu_schema.schemas.python.callable import CallableAnalysisBase
from gyomu_schema.schemas.python.class_analysis import (
    ClassAnalysis,
    ClassBase,
    ClassTypeAliasAnalysis,
    ClassVariableAnalysis,
    InnerClassAnalysis,
)
from gyomu_schema.schemas.python.decorator import DecoratorAnalysis, DecoratorArgument
from gyomu_schema.schemas.python.dependency import (
    DependencyAnalysis,
    DependencySummary,
    ImportedSymbolDependency,
    LocalFileDependency,
)
from gyomu_schema.schemas.python.docstring import (
    DocstringAnalysis,
    DocstringCustomListSection,
    DocstringCustomNamedSectionItem,
    DocstringCustomSection,
    DocstringExamplesSection,
    DocstringExamplesSectionItem,
    DocstringGyomuContextSection,
    DocstringNotesSection,
    DocstringParametersSection,
    DocstringParametersSectionItem,
    DocstringRaisesSection,
    DocstringRaisesSectionItem,
    DocstringReturnsSection,
    DocstringReturnsSectionItem,
    DocstringSection,
    DocstringSectionKind,
    DocstringStyle,
    DocstringTextSection,
)
from gyomu_schema.schemas.python.file_analysis import (
    FileAnalysisContext,
    FileAnalysisMetadata,
)
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.import_analysis import ImportAnalysis, ImportKind
from gyomu_schema.schemas.python.location import SourceLocation
from gyomu_schema.schemas.python.method_analysis import MethodAnalysis
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.parameter import ParameterAnalysis, ParameterKind
from gyomu_schema.schemas.python.pydantic import PydanticFieldAnalysis
from gyomu_schema.schemas.python.pyproject import PyProjectToml
from gyomu_schema.schemas.python.symbol import MemberAnalysis, SymbolAnalysis
from gyomu_schema.schemas.python.symbol_base import (
    DeclarationAnalysisBase,
    DeclarationKind,
    MemberAnalysisBase,
    SymbolAnalysisBase,
)
from gyomu_schema.schemas.python.type.expression import (
    AnnotationAssignStatementAnalysis,
    ArgumentAnalysis,
    ArgumentsAnalysis,
    AssertStatementAnalysis,
    AssignStatementAnalysis,
    AttributeExpressionAnalysis,
    AugAssignStatementAnalysis,
    AwaitExpressionAnalysis,
    BinaryOperator,
    BinOpExpressionAnalysis,
    BoolOperator,
    BoolOpExpressionAnalysis,
    BreakStatementAnalysis,
    CallExpressionAnalysis,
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
from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SourceRelativePath,
    SymbolId,
    WorkspaceRelativePath,
)
from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.schemas.python.visibility import Visibility
from gyomu_schema.schemas.snapshot.types import (
    FileAdded,
    FileChange,
    FileDeleted,
    FileSnapshot,
    FileUpdated,
    ProjectSnapshot,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_schema.utility.execution_timer import ExecutionTimer

FIXTURES_ROOT = FullPath(Path(__file__).parent / "fixtures")

print("LOADED DOCSTRING TESTS.HELPERS")


def build_declaration_identity(
    module_path: PythonPath, symbol_name: str
) -> DeclarationIdentity:
    return DeclarationIdentity(
        symbol_id=SymbolId(f"{module_path}::{symbol_name}"),
        declaration_id=DeclarationId("."),
    )


def create_declaration_identity(
    symbol_id: SymbolId = SymbolId("test::Test"),
    declaration_id: DeclarationId = DeclarationId("."),
) -> DeclarationIdentity:
    return DeclarationIdentity(
        symbol_id=symbol_id,
        declaration_id=declaration_id,
    )


def simple_create_declaration_identity(id: str = "test::Test") -> DeclarationIdentity:
    return DeclarationIdentity(
        symbol_id=SymbolId(id),
        declaration_id=DeclarationId("."),
    )


def create_source_location(
    start_line: int = 1,
    start_column: int = 0,
    start_offset: int = 0,
    end_line: int = 1,
    end_column: int = 0,
    end_offset: int = 0,
) -> SourceLocation:
    return SourceLocation(
        start_line=start_line,
        start_column=start_column,
        start_offset=start_offset,
        end_line=end_line,
        end_column=end_column,
        end_offset=end_offset,
    )


_default_identity = DeclarationIdentity(
    symbol_id=SymbolId("test.User"),
    declaration_id=DeclarationId("."),
)


def create_type_alias_analysis(
    name: str = "test_alias",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity("test_alias"),
    location: SourceLocation = create_source_location(),
    dependencies: tuple[DependencyAnalysis, ...] = (),
    indent: int = 0,
    kind: Literal[DeclarationKind.TYPEALIAS] = DeclarationKind.TYPEALIAS,
    alias_type: TypeAnalysis | None = None,
) -> TypeAliasAnalysis:
    return TypeAliasAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        dependencies=dependencies,
        indent=indent,
        kind=kind,
        alias_type=alias_type,
    )


def create_class_type_alias_analysis(
    name: str = "test_func",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity(),
    location: SourceLocation | None = None,
    indent: int | None = None,
    kind: Literal[DeclarationKind.TYPEALIAS] = DeclarationKind.TYPEALIAS,
    alias_type: TypeAnalysis | None = None,
) -> ClassTypeAliasAnalysis:
    return ClassTypeAliasAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        indent=indent,
        kind=kind,
        alias_type=alias_type,
    )


def create_variable_analysis(
    name: str = "test_func",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity("test_func"),
    location: SourceLocation = create_source_location(),
    dependencies: tuple[DependencyAnalysis, ...] = (),
    indent: int = 0,
    kind: Literal[DeclarationKind.VARIABLE] = DeclarationKind.VARIABLE,
    type: TypeAnalysis | None = None,
    value_source: str | None = None,
    value_expression: ExpressionAnalysis | None = None,
    pydantic: PydanticFieldAnalysis | None = None,
) -> VariableAnalysis:
    return VariableAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        dependencies=dependencies,
        indent=indent,
        kind=kind,
        type=type,
        value_source=value_source,
        value_expression=value_expression,
        pydantic=pydantic,
    )


def create_class_variable_analysis(
    name: str = "test_variable",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity("test_variable"),
    location: SourceLocation | None = None,
    indent: int | None = None,
    kind: Literal[DeclarationKind.VARIABLE] = DeclarationKind.VARIABLE,
    type: TypeAnalysis | None = None,
    value_source: str | None = None,
    pydantic: PydanticFieldAnalysis | None = None,
    is_property: bool = False,
) -> ClassVariableAnalysis:
    return ClassVariableAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        indent=indent,
        kind=kind,
        type=type,
        value_source=value_source,
        pydantic=pydantic,
        is_property=is_property,
    )


def create_function_analysis(
    name: str = "test_func",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity("test_func"),
    location: SourceLocation = create_source_location(),
    dependencies: tuple[DependencyAnalysis, ...] = (),
    indent: int = 0,
    parameters: tuple[ParameterAnalysis, ...] = (),
    return_type: TypeAnalysis | None = None,
    is_async: bool = False,
    is_ellipsis_only: bool = False,
    kind: Literal[DeclarationKind.FUNCTION] = DeclarationKind.FUNCTION,
) -> FunctionAnalysis:
    return FunctionAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        dependencies=dependencies,
        indent=indent,
        parameters=parameters,
        return_type=return_type,
        is_async=is_async,
        is_ellipsis_only=is_ellipsis_only,
        kind=kind,
    )


def create_method_analysis(
    name: str = "test_func",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity(),
    location: SourceLocation | None = None,
    indent: int | None = None,
    parameters: tuple[ParameterAnalysis, ...] = (),
    return_type: TypeAnalysis | None = None,
    is_async: bool = False,
    is_ellipsis_only: bool = False,
    kind: Literal[DeclarationKind.METHOD] = DeclarationKind.METHOD,
) -> MethodAnalysis:
    return MethodAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        indent=indent,
        parameters=parameters,
        return_type=return_type,
        is_async=is_async,
        is_ellipsis_only=is_ellipsis_only,
        kind=kind,
    )


def create_class_analysis(
    name: str = "test_class",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity(),
    location: SourceLocation = create_source_location(),
    dependencies: tuple[DependencyAnalysis, ...] = (),
    indent: int = 0,
    bases: tuple[TypeAnalysis, ...] = tuple(),
    methods: tuple[MethodAnalysis, ...] = tuple(),
    variables: tuple[ClassVariableAnalysis, ...] = tuple(),
    type_aliases: tuple[ClassTypeAliasAnalysis, ...] = tuple(),
    inner_classes: tuple[InnerClassAnalysis, ...] = tuple(),
    kind: Literal[DeclarationKind.CLASS] = DeclarationKind.CLASS,
    has_type_parameters: bool = False,
) -> ClassAnalysis:
    return ClassAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        dependencies=dependencies,
        indent=indent,
        bases=bases,
        methods=methods,
        variables=variables,
        type_aliases=type_aliases,
        inner_classes=inner_classes,
        kind=kind,
        has_type_parameters=has_type_parameters,
    )


def create_inner_class_analysis(
    name: str = "test_class",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = simple_create_declaration_identity(),
    location: SourceLocation | None = None,
    indent: int | None = None,
    bases: tuple[TypeAnalysis, ...] = (),
    methods: tuple[MethodAnalysis, ...] = tuple(),
    variables: tuple[ClassVariableAnalysis, ...] = (),
    type_aliases: tuple[ClassTypeAliasAnalysis, ...] = (),
    inner_classes: tuple[InnerClassAnalysis, ...] = (),
    kind: Literal[DeclarationKind.CLASS] = DeclarationKind.CLASS,
) -> InnerClassAnalysis:
    return InnerClassAnalysis(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        indent=indent,
        bases=bases,
        methods=methods,
        variables=variables,
        type_aliases=type_aliases,
        inner_classes=inner_classes,
        kind=kind,
    )


def create_pydantic_field_analysis(
    default_source: str | None = None,
    description: str | None = None,
    alias: str | None = None,
    required: bool = True,
) -> PydanticFieldAnalysis:
    return PydanticFieldAnalysis(
        default_source=default_source,
        description=description,
        alias=alias,
        required=required,
    )


def create_literal_value(
    value: str | bytes | bool | int | float | complex = "test",
) -> LiteralValue:
    return LiteralValue(
        value=value,
    )


def create_name_structure_analysis(
    kind: TypeStructureKind = TypeStructureKind.ATTRIBUTE,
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


def create_module_analysis(
    path: SourceRelativePath = SourceRelativePath(Path(".")),
    name: str = "test",
    module_name: PythonPath = PythonPath(""),
    docstring: DocstringAnalysis | None = None,
    imports: tuple[ImportAnalysis, ...] = tuple(),
    symbols: tuple[SymbolAnalysis, ...] = (),
) -> ModuleAnalysis:
    return ModuleAnalysis(
        path=path,
        name=name,
        module_name=module_name,
        docstring=docstring,
        imports=imports,
        symbols=symbols,
    )


def create_file_analysis_metadata(
    parsed_docstring: dict[DeclarationIdentity, DocstringAnalysis] = {},
    symbols: dict[DeclarationIdentity, SymbolAnalysis | MemberAnalysis] = {},
) -> FileAnalysisMetadata:
    return FileAnalysisMetadata(
        parsed_docstring=parsed_docstring,
        symbols=symbols,
    )


def create_file_analysis_context(
    metadata: FileAnalysisMetadata = create_file_analysis_metadata(),
    analysis: ModuleAnalysis = create_module_analysis(),
    source_lines: tuple[str, ...] = (),
) -> FileAnalysisContext:
    return FileAnalysisContext(
        metadata=metadata,
        analysis=analysis,
        source_lines=source_lines,
    )


def build_file_analysis_context(
    symbol: SymbolAnalysis | MemberAnalysis | None = None,
    symbol2: SymbolAnalysis | MemberAnalysis | None = None,
    symbol3: SymbolAnalysis | MemberAnalysis | None = None,
    module_path: SourceRelativePath | None = None,
    module_name: str = "test",
    python_path: PythonPath | None = None,
) -> FileAnalysisContext:
    symbols: dict[DeclarationIdentity, SymbolAnalysis | MemberAnalysis]
    symbols = dict([(symbol.identity, symbol)]) if symbol else dict()
    analysis_symbols: list[SymbolAnalysis] = []
    if isinstance(
        symbol, VariableAnalysis | ClassAnalysis | FunctionAnalysis | TypeAliasAnalysis
    ):
        analysis_symbols.append(symbol)
    if symbol2:
        symbols[symbol2.identity] = symbol2
        if isinstance(
            symbol2,
            VariableAnalysis | ClassAnalysis | FunctionAnalysis | TypeAliasAnalysis,
        ):
            analysis_symbols.append(symbol2)
    if symbol3:
        symbols[symbol3.identity] = symbol3
        if isinstance(
            symbol3,
            VariableAnalysis | ClassAnalysis | FunctionAnalysis | TypeAliasAnalysis,
        ):
            analysis_symbols.append(symbol3)
    return FileAnalysisContext(
        metadata=FileAnalysisMetadata(parsed_docstring=dict(), symbols=symbols),
        analysis=ModuleAnalysis(
            path=SourceRelativePath(Path("test.py"))
            if module_path is None
            else module_path,
            name=module_name,
            module_name=PythonPath("test") if python_path is None else python_path,
            docstring=None,
            imports=tuple(),
            symbols=tuple(analysis_symbols),
        ),
        source_lines=(),
    )


def create_docstring_analysis(
    raw: str = "test",
    summary: str | None = None,
    description: str | None = None,
    style: DocstringStyle = DocstringStyle.GOOGLE,
    location: SourceLocation = create_source_location(),
    sections: tuple[DocstringSection, ...] = tuple(),
    indent: int = 1,
) -> DocstringAnalysis:
    return DocstringAnalysis(
        raw=raw,
        summary=summary,
        description=description,
        style=style,
        location=location,
        sections=sections,
        indent=indent,
    )


def create_parameter_section(
    items: tuple[DocstringParametersSectionItem, ...],
) -> DocstringParametersSection:
    return DocstringParametersSection(items=items)


def create_parameter_section_item(
    name: str,
    description: str,
    type: str | None = None,
) -> DocstringParametersSectionItem:
    return DocstringParametersSectionItem(name=name, description=description, type=type)


def create_return_section(
    type: str | None, description: str
) -> DocstringReturnsSection:
    return DocstringReturnsSection(
        item=DocstringReturnsSectionItem(type=type, description=description)
    )


def create_raise_section(
    items: tuple[DocstringRaisesSectionItem, ...],
) -> DocstringRaisesSection:
    return DocstringRaisesSection(items=items)


def create_raise_section_item(
    type: str, description: str
) -> DocstringRaisesSectionItem:
    return DocstringRaisesSectionItem(type=type, description=description)


def create_example_section(values: tuple[str, ...]) -> DocstringExamplesSection:
    return DocstringExamplesSection(
        items=tuple([DocstringExamplesSectionItem(value=val) for val in values])
    )


def create_note_section(value: str) -> DocstringNotesSection:
    return DocstringNotesSection(value=value)


def create_gyomu_context_section(value: str) -> DocstringGyomuContextSection:
    return DocstringGyomuContextSection(value=value)


def create_custom_section(title: str, value: str) -> DocstringCustomSection:
    return DocstringCustomSection(title=title, value=value)


def create_custom_named_section_item(
    value: str,
    name: str | None = None,
) -> DocstringCustomNamedSectionItem:
    return DocstringCustomNamedSectionItem(name=name, value=value)


def create_custom_list_section(
    title: str, items: tuple[DocstringCustomNamedSectionItem, ...]
) -> DocstringCustomListSection:
    return DocstringCustomListSection(title=title, items=items)


def create_import_dependency_analysis(id: str) -> DependencyAnalysis:
    return DependencyAnalysis(
        source=simple_create_declaration_identity(id),
        target=ImportedSymbolDependency(symbol_id=SymbolId(id)),
    )


def create_local_file_dependency(
    scope: Literal["local-file"] = "local-file",
    symbol_id: SymbolId = SymbolId("test::Test"),
) -> LocalFileDependency:
    return LocalFileDependency(
        scope=scope,
        symbol_id=symbol_id,
    )


def create_local_dependency_analysis(id: str) -> DependencyAnalysis:
    return DependencyAnalysis(
        source=simple_create_declaration_identity(id),
        target=LocalFileDependency(symbol_id=SymbolId(id)),
    )


def create_dependency_summary(
    target: LocalFileDependency
    | ImportedSymbolDependency = create_local_file_dependency(),
) -> DependencySummary:
    return DependencySummary(
        target=target,
    )


def create_gyomu_io_error(
    message: str = "test",
    layer: IOLayer = IOLayer.FILESYSTEM,
    operation: IOOperation = IOOperation.WRITE,
    target: str | None = None,
    retryable: bool = False,
    reason: str | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> GyomuIoError:
    return GyomuIoError(
        message=message,
        layer=layer,
        operation=operation,
        target=target,
        retryable=retryable,
        reason=reason,
        context=context,
        details=details,
    )


def create_gyomu_error(
    message: str = "error",
    operation: str = "test operation",
    domain: str = "test domain",
    reason: GyomuErrorReason = "external_failure",
    retryable: bool = False,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> GyomuError:
    return GyomuError(
        message=message,
        operation=operation,
        domain=domain,
        reason=reason,
        retryable=retryable,
        context=context,
        details=details,
    )


def create_config_error(
    message: str = "config error",
    phase: ConfigPhase = "load",
    source: ConfigSource = "json",
    schema: object | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> ConfigError:
    return ConfigError(
        message=message,
        phase=phase,
        source=source,
        schema=schema,
        context=context,
        details=details,
    )


def create_validation_error(
    message: str = "test",
    location: tuple[str | int, ...] | None = None,
    input: object | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> ValidationError:
    return ValidationError(
        message=message,
        location=location,
        input=input,
        context=context,
        details=details,
    )


def create_retry_option(
    max_attempts: int | None = None,
) -> RetryOption:
    return RetryOption(
        max_attempts=max_attempts,
    )


def create_import_analysis(
    local_name: str = "BaseModel",
    imported_name: str = "pydantic.BaseModel",
    kind: ImportKind = ImportKind.SYMBOL,
    start_line: int = 1,
    end_line: int = 1,
) -> ImportAnalysis:
    return ImportAnalysis(
        local_name=local_name,
        imported_name=imported_name,
        kind=kind,
        start_line=start_line,
        end_line=end_line,
    )


def create_literal_parameter(
    kind: Literal[ParameterExpressionType.LITERAL] = ParameterExpressionType.LITERAL,
    value: str | bytes | bool | int | float | complex | None = None,
) -> LiteralParameter:
    return LiteralParameter(
        kind=kind,
        value=value,
    )


def create_none_parameter(
    kind: Literal[ParameterExpressionType.NONE] = ParameterExpressionType.NONE,
) -> NoneParameter:
    return NoneParameter(
        kind=kind,
    )


def create_name_parameter(
    kind: Literal[ParameterExpressionType.NAME] = ParameterExpressionType.NAME,
    name: str = "parameter1",
    symbol_id: SymbolId | None = None,
) -> NameParameter:
    return NameParameter(
        kind=kind,
        name=name,
        symbol_id=symbol_id,
    )


def create_attribute_parameter(
    kind: Literal[ParameterExpressionType.ATTR] = ParameterExpressionType.ATTR,
    value: Parameter = create_name_parameter(),
    attribute: str = "member",
) -> AttributeParameter:
    return AttributeParameter(
        kind=kind,
        value=value,
        attribute=attribute,
    )


def create_tuple_parameter(
    kind: Literal[ParameterExpressionType.TUPLE] = ParameterExpressionType.TUPLE,
    elements: tuple[Parameter, ...] = (create_literal_parameter(),),
) -> TupleParameter:
    return TupleParameter(
        kind=kind,
        elements=elements,
    )


def create_list_parameter(
    kind: Literal[ParameterExpressionType.LIST] = ParameterExpressionType.LIST,
    elements: tuple[Parameter, ...] = (create_literal_parameter(),),
) -> ListParameter:
    return ListParameter(
        kind=kind,
        elements=elements,
    )


def create_dict_entry(
    key: Parameter = create_literal_parameter(),
    value: Parameter = create_literal_parameter(),
) -> DictEntry:
    return DictEntry(
        key=key,
        value=value,
    )


def create_dict_parameter(
    kind: Literal[ParameterExpressionType.DICT] = ParameterExpressionType.DICT,
    entries: tuple[DictEntry, ...] = (create_dict_entry(),),
) -> DictParameter:
    return DictParameter(
        kind=kind,
        entries=entries,
    )


def create_keyword_argument(
    name: str = "arg1",
    value: Parameter = create_literal_parameter(),
) -> KeywordArgument:
    return KeywordArgument(
        name=name,
        value=value,
    )


def create_call_parameter(
    kind: Literal[ParameterExpressionType.CALL] = ParameterExpressionType.CALL,
    callable_identity: DeclarationIdentity = simple_create_declaration_identity(),
    args: tuple[Parameter, ...] = (),
    kwargs: tuple[KeywordArgument, ...] = (),
) -> CallParameter:
    return CallParameter(
        kind=kind,
        callable_identity=callable_identity,
        args=args,
        kwargs=kwargs,
    )


def create_argument(
    arg: str = "arg",
    annotation: Parameter = create_name_parameter(),
) -> Argument:
    return Argument(
        arg=arg,
        annotation=annotation,
    )


def create_arguments(
    posonlyargs: tuple[Argument, ...] = (),
    args: tuple[Argument, ...] = (),
    vararg: Argument | None = None,
    kwonlyargs: tuple[Argument, ...] = (),
    kw_defaults: tuple[Parameter, ...] = (),
    kwarg: Argument | None = None,
    defaults: tuple[Parameter, ...] = (),
) -> Arguments:
    return Arguments(
        posonlyargs=posonlyargs,
        args=args,
        vararg=vararg,
        kwonlyargs=kwonlyargs,
        kw_defaults=kw_defaults,
        kwarg=kwarg,
        defaults=defaults,
    )


def create_lambda_parameter(
    kind: Literal[ParameterExpressionType.LAMBDA] = ParameterExpressionType.LAMBDA,
    args: Arguments = create_arguments(),
    body: Parameter = create_name_parameter(),
) -> LambdaParameter:
    return LambdaParameter(
        kind=kind,
        args=args,
        body=body,
    )


def create_parameter_default(
    name: str = "parameter",
    value: Parameter | None = None,
) -> ParameterDefault:
    return ParameterDefault(
        name=name,
        value=value,
    )


def create_model_default(
    symbol_name: str = "test",
    parameters: tuple[ParameterDefault, ...] = (create_parameter_default(),),
) -> ModelDefault:
    return ModelDefault(
        symbol_name=symbol_name,
        parameters=parameters,
    )


def create_model_defaults(
    models: tuple[ModelDefault, ...] = (create_model_default(),),
) -> ModelDefaults:
    return ModelDefaults(
        models=models,
    )


def create_primitive_default(
    type_name: str = "str",
    parameter: Parameter = create_literal_parameter(),
) -> PrimitiveDefault:
    return PrimitiveDefault(
        type_name=type_name,
        parameter=parameter,
    )


def create_symbol_default(
    symbol_name: str = "test",
    parameter: Parameter = create_call_parameter(),
) -> SymbolDefault:
    return SymbolDefault(
        symbol_name=symbol_name,
        parameter=parameter,
    )


def create_symbol_defaults(
    symbols: tuple[SymbolDefault, ...] = (create_symbol_default(),),
) -> SymbolDefaults:
    return SymbolDefaults(
        symbols=symbols,
    )


def create_package_model_defaults(
    models_per_module_path: dict[PythonPath, SymbolDefaults] = {
        PythonPath("test"): create_symbol_defaults()
    },
    primitives_per_type: dict[str, PrimitiveDefault] = {
        "str": create_primitive_default()
    },
) -> PackageModelDefaults:
    return PackageModelDefaults(
        models_per_module_path=models_per_module_path,
        primitives_per_type=primitives_per_type,
    )


def create_conversation_schema(
    system: MessageSchema | None = None,
    messages: tuple[MessageSchema, ...] = (),
    request: MessageSchema | None = None,
) -> ConversationSchema:
    return ConversationSchema(
        system=system,
        messages=messages,
        request=request,
    )


def create_file_snapshot(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(
        Path("src/test.py")
    ),
    raw_hash: str = "ABCDEF",
    modified_at: datetime = datetime.now(),
) -> FileSnapshot:
    return FileSnapshot(
        project_relative_path=project_relative_path,
        raw_hash=raw_hash,
        modified_at=modified_at,
    )


def create_project_snapshot(
    project_root: WorkspaceRelativePath = WorkspaceRelativePath(
        Path("packages/temp_project")
    ),
    files: tuple[FileSnapshot, ...] = (),
) -> ProjectSnapshot:
    return ProjectSnapshot(
        project_root=project_root,
        files=files,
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


def create_interaction_cancelled() -> InteractionCancelled:
    return InteractionCancelled()


def create_execution_timer(
    started_at: datetime = datetime(2026, 11, 28),
    _started_monotonic: float = 1.0,
) -> ExecutionTimer:
    return ExecutionTimer(
        started_at=started_at,
        _started_monotonic=_started_monotonic,
    )


def create_class_base(
    bases: tuple[TypeAnalysis, ...] = (),
    methods: tuple[MethodAnalysis, ...] = (),
    variables: tuple[ClassVariableAnalysis, ...] = (),
    type_aliases: tuple[ClassTypeAliasAnalysis, ...] = (),
    inner_classes: tuple[InnerClassAnalysis, ...] = (),
) -> ClassBase:
    return ClassBase(
        bases=bases,
        methods=methods,
        variables=variables,
        type_aliases=type_aliases,
        inner_classes=inner_classes,
    )


def create_market_holiday(
    id: UUID = uuid4(),
    market: str = "test",
    holiday: date = date(2026, 11, 28),
) -> MarketHoliday:
    return MarketHoliday(
        id=id,
        market=market,
        holiday=holiday,
    )


def create_parameter_master_base(
    item_key: str = "test",
    item_value: str = "test",
    item_fromdate: str | None = None,
) -> ParameterMasterBase:
    return ParameterMasterBase(
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
    )


def create_parameter_master(
    item_key: str = "test",
    item_value: str = "test",
    item_fromdate: str | None = None,
    id: UUID = uuid4(),
) -> ParameterMaster:
    return ParameterMaster(
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
        id=id,
    )


def create_parameter_master_create(
    item_key: str = "test",
    item_value: str = "test",
    item_fromdate: str | None = None,
) -> ParameterMasterCreate:
    return ParameterMasterCreate(
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
    )


def create_parameter_master_update(
    id: UUID = uuid4(),
    item_key: str | None = None,
    item_value: str | None = None,
    item_fromdate: str | None = None,
) -> ParameterMasterUpdate:
    return ParameterMasterUpdate(
        id=id,
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
    )


def create_user(
    user_id: str = "test",
) -> User:
    return User(
        user_id=user_id,
    )


def create_update_debug_info_option(
    dump_to_file: bool = False,
    keyword: str | None = None,
    trace: bool = False,
    docstring_update_context: bool = False,
    docstring_update_plan: bool = False,
    merge_plan: bool = False,
    updated_symbol_docstring: bool = False,
    rendered_symbol_docstring: bool = False,
    file_update_plan: bool = False,
) -> UpdateDebugInfoOption:
    return UpdateDebugInfoOption(
        dump_to_file=dump_to_file,
        keyword=keyword,
        trace=trace,
        docstring_update_context=docstring_update_context,
        docstring_update_plan=docstring_update_plan,
        merge_plan=merge_plan,
        updated_symbol_docstring=updated_symbol_docstring,
        rendered_symbol_docstring=rendered_symbol_docstring,
        file_update_plan=file_update_plan,
    )


def create_update_action_option(
    no_llm_request: bool = False,
    no_update_docstring: bool = False,
) -> UpdateActionOption:
    return UpdateActionOption(
        no_llm_request=no_llm_request,
        no_update_docstring=no_update_docstring,
    )


def create_decorator_argument(
    expression: TypeExpression = create_literal_value(value="test"),
    name: str | None = None,
) -> DecoratorArgument:
    return DecoratorArgument(
        expression=expression,
        name=name,
    )


def create_decorator_analysis(
    name: str = "test",
    arguments: tuple[DecoratorArgument, ...] = (),
    location: SourceLocation | None = None,
) -> DecoratorAnalysis:
    return DecoratorAnalysis(
        name=name,
        arguments=arguments,
        location=location,
    )


def create_declaration_analysis_base(
    name: str = "test",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = create_declaration_identity(),
) -> DeclarationAnalysisBase:
    return DeclarationAnalysisBase(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
    )


def create_symbol_analysis_base(
    name: str = "test",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = create_declaration_identity(),
    location: SourceLocation = create_source_location(),
    dependencies: tuple[DependencyAnalysis, ...] = (),
    indent: int = 1,
) -> SymbolAnalysisBase:
    return SymbolAnalysisBase(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        dependencies=dependencies,
        indent=indent,
    )


def create_member_analysis_base(
    name: str = "test",
    visibility: Visibility = Visibility.PUBLIC,
    docstring: DocstringAnalysis | None = None,
    decorators: tuple[DecoratorAnalysis, ...] = (),
    identity: DeclarationIdentity = create_declaration_identity(),
    location: SourceLocation | None = None,
    indent: int | None = None,
) -> MemberAnalysisBase:
    return MemberAnalysisBase(
        name=name,
        visibility=visibility,
        docstring=docstring,
        decorators=decorators,
        identity=identity,
        location=location,
        indent=indent,
    )


def create_gyomu_timeout_error(
    message: str = "test",
    action: str = "test",
    timeout_seconds: float = 1.0,
    interval_seconds: float | None = None,
    elapsed_seconds: float | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> GyomuTimeoutError:
    return GyomuTimeoutError(
        message=message,
        action=action,
        timeout_seconds=timeout_seconds,
        interval_seconds=interval_seconds,
        elapsed_seconds=elapsed_seconds,
        context=context,
        details=details,
    )


def create_concept_debug_info_option(
    dump_to_file: bool = False,
    keyword: str | None = None,
    trace: bool = False,
    directory_concept: bool = False,
    package_concept: bool = False,
    package_analysis: bool = False,
    readme_sections: bool = False,
    llm_context_sections: bool = False,
) -> ConceptDebugInfoOption:
    return ConceptDebugInfoOption(
        dump_to_file=dump_to_file,
        keyword=keyword,
        trace=trace,
        directory_concept=directory_concept,
        package_concept=package_concept,
        package_analysis=package_analysis,
        readme_sections=readme_sections,
        llm_context_sections=llm_context_sections,
    )


def create_concept_action_option(
    no_llm_request: bool = False,
    write_to_temp_folder: bool = False,
) -> ConceptActionOption:
    return ConceptActionOption(
        no_llm_request=no_llm_request,
        write_to_temp_folder=write_to_temp_folder,
    )


def create_database_error(
    message: str = "test",
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> DatabaseError:
    return DatabaseError(
        message=message,
        context=context,
        details=details,
    )


def create_callable_analysis_base(
    parameters: tuple[ParameterAnalysis, ...] = (),
    return_type: TypeAnalysis | None = None,
    is_async: bool = False,
    is_ellipsis_only: bool = False,
) -> CallableAnalysisBase:
    return CallableAnalysisBase(
        parameters=parameters,
        return_type=return_type,
        is_async=is_async,
        is_ellipsis_only=is_ellipsis_only,
    )


def create_parameter_analysis(
    name: str = "test",
    kind: ParameterKind = ParameterKind.KEYWORD_ONLY,
    type: TypeAnalysis | None = None,
    default: ExpressionAnalysis | None = None,
) -> ParameterAnalysis:
    return ParameterAnalysis(
        name=name,
        kind=kind,
        type=type,
        default=default,
    )


def create_imported_symbol_dependency(
    scope: Literal["import"] = "import",
    symbol_id: SymbolId = SymbolId("test::Test"),
) -> ImportedSymbolDependency:
    return ImportedSymbolDependency(
        scope=scope,
        symbol_id=symbol_id,
    )


def create_dependency_analysis(
    source: DeclarationIdentity = create_declaration_identity(),
    target: LocalFileDependency
    | ImportedSymbolDependency = create_local_file_dependency(),
) -> DependencyAnalysis:
    return DependencyAnalysis(
        source=source,
        target=target,
    )


def create_execution_option(
    no_llm_request: bool = False,
) -> ExecutionOption:
    return ExecutionOption(
        no_llm_request=no_llm_request,
    )


def create_logger_config(
    level: LogLevel = LogLevel.INFO,
    console_enabled: bool = False,
    log_directory: Path | None = None,
    log_filename: str | None = None,
    timestamped_filename: bool = False,
) -> LoggerConfig:
    return LoggerConfig(
        level=level,
        console_enabled=console_enabled,
        log_directory=log_directory,
        log_filename=log_filename,
        timestamped_filename=timestamped_filename,
    )


def create_db_config(
    connection_string: str = "test",
) -> DbConfig:
    return DbConfig(
        connection_string=connection_string,
    )


def create_docstring_text_section(
    kind: Literal[DocstringSectionKind.TEXT] = DocstringSectionKind.TEXT,
    value: str = "test",
) -> DocstringTextSection:
    return DocstringTextSection(
        kind=kind,
        value=value,
    )


def create_docstring_parameters_section_item(
    name: str = "test",
    type: str | None = None,
    description: str = "test",
) -> DocstringParametersSectionItem:
    return DocstringParametersSectionItem(
        name=name,
        type=type,
        description=description,
    )


def create_docstring_parameters_section(
    kind: Literal[DocstringSectionKind.ARGS] = DocstringSectionKind.ARGS,
    items: tuple[DocstringParametersSectionItem, ...] = (),
) -> DocstringParametersSection:
    return DocstringParametersSection(
        kind=kind,
        items=items,
    )


def create_docstring_returns_section_item(
    type: str | None = None,
    description: str = "test",
) -> DocstringReturnsSectionItem:
    return DocstringReturnsSectionItem(
        type=type,
        description=description,
    )


def create_docstring_returns_section(
    kind: Literal[DocstringSectionKind.RETURNS] = DocstringSectionKind.RETURNS,
    item: DocstringReturnsSectionItem = create_docstring_returns_section_item(),
) -> DocstringReturnsSection:
    return DocstringReturnsSection(
        kind=kind,
        item=item,
    )


def create_docstring_raises_section_item(
    type: str = "test",
    description: str = "test",
) -> DocstringRaisesSectionItem:
    return DocstringRaisesSectionItem(
        type=type,
        description=description,
    )


def create_docstring_raises_section(
    kind: Literal[DocstringSectionKind.RAISES] = DocstringSectionKind.RAISES,
    items: tuple[DocstringRaisesSectionItem, ...] = (),
) -> DocstringRaisesSection:
    return DocstringRaisesSection(
        kind=kind,
        items=items,
    )


def create_docstring_examples_section_item(
    value: str = "test",
) -> DocstringExamplesSectionItem:
    return DocstringExamplesSectionItem(
        value=value,
    )


def create_docstring_examples_section(
    kind: Literal[DocstringSectionKind.EXAMPLES] = DocstringSectionKind.EXAMPLES,
    items: tuple[DocstringExamplesSectionItem, ...] = (),
) -> DocstringExamplesSection:
    return DocstringExamplesSection(
        kind=kind,
        items=items,
    )


def create_docstring_gyomu_context_section(
    kind: Literal[
        DocstringSectionKind.GYOMU_CONTEXT
    ] = DocstringSectionKind.GYOMU_CONTEXT,
    value: str = "test",
) -> DocstringGyomuContextSection:
    return DocstringGyomuContextSection(
        kind=kind,
        value=value,
    )


def create_docstring_custom_section(
    kind: Literal[DocstringSectionKind.CUSTOM] = DocstringSectionKind.CUSTOM,
    title: str = "test",
    value: str = "test",
) -> DocstringCustomSection:
    return DocstringCustomSection(
        kind=kind,
        title=title,
        value=value,
    )


def create_docstring_custom_named_section_item(
    name: str | None = None,
    value: str = "test",
) -> DocstringCustomNamedSectionItem:
    return DocstringCustomNamedSectionItem(
        name=name,
        value=value,
    )


def create_docstring_custom_list_section(
    kind: Literal[DocstringSectionKind.CUSTOM_LIST] = DocstringSectionKind.CUSTOM_LIST,
    title: str = "test",
    items: tuple[DocstringCustomNamedSectionItem, ...] = (),
) -> DocstringCustomListSection:
    return DocstringCustomListSection(
        kind=kind,
        title=title,
        items=items,
    )


def create_docstring_notes_section(
    kind: Literal[DocstringSectionKind.NOTES] = DocstringSectionKind.NOTES,
    value: str = "test",
) -> DocstringNotesSection:
    return DocstringNotesSection(
        kind=kind,
        value=value,
    )


def create_translation_error(
    message: str = "test",
    phase: TranslationPhase = "translate",
    section_id: str = "test",
    content_type: str = "test",
    translation_id: int | None = None,
    validation_code: str | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> TranslationError:
    return TranslationError(
        message=message,
        phase=phase,
        section_id=section_id,
        content_type=content_type,
        translation_id=translation_id,
        validation_code=validation_code,
        context=context,
        details=details,
    )


def create_ai_retry_immediate() -> AiRetryImmediate:
    return AiRetryImmediate()


def create_ai_retry_exponential() -> AiRetryExponential:
    return AiRetryExponential()


def create_ai_retry_after(
    delay_second: float = 1.0,
) -> AiRetryAfter:
    return AiRetryAfter(
        delay_second=delay_second,
    )


def create_ai_retry_resolution(
    strategy: AiRetryStrategy = AiRetryImmediate(),
) -> AiRetryResolution:
    return AiRetryResolution(
        strategy=strategy,
    )


def create_ai_fallback_resolution() -> AiFallbackResolution:
    return AiFallbackResolution()


def create_ai_fail_resolution() -> AiFailResolution:
    return AiFailResolution()


def create_ai_error(
    message: str = "test",
    operation: AiOperation = AiOperation.GENERATE,
    model_key: str | None = None,
    model: str | None = None,
    phase: AiErrorPhase = AiErrorPhase.REQUEST,
    resolution: AiErrorResolution = AiFailResolution(),
    status_code: int | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> AiError:
    return AiError(
        message=message,
        operation=operation,
        model_key=model_key,
        model=model,
        phase=phase,
        resolution=resolution,
        status_code=status_code,
        context=context,
        details=details,
    )


def create_concept_option(
    debug_info: ConceptDebugInfoOption = create_concept_debug_info_option(),
    no_check_cache: bool = False,
    action: ConceptActionOption = create_concept_action_option(),
    target_folder: ProjectRelativePath | None = None,
    changed_files: tuple[FileChange, ...] | None = None,
) -> ConceptOption:
    return ConceptOption(
        debug_info=debug_info,
        no_check_cache=no_check_cache,
        action=action,
        target_folder=target_folder,
        changed_files=changed_files,
    )


def create_py_project_toml(
    name: str = "test",
    version: str = "test",
) -> PyProjectToml:
    return PyProjectToml(
        name=name,
        version=version,
    )


def create_environment_loader_option(
    variables: Mapping[str, str] = {},
    use_dot_env: bool = False,
    dot_env_path: Path | None = None,
) -> EnvironmentLoaderOption:
    return EnvironmentLoaderOption(
        variables=variables,
        use_dot_env=use_dot_env,
        dot_env_path=dot_env_path,
    )


def create_base_file_loader_option(
    file_path: Path = Path("src"),
) -> BaseFileLoaderOption:
    return BaseFileLoaderOption(
        file_path=file_path,
    )


def create_json_loader_option(
    file_path: Path = Path("src"),
) -> JsonLoaderOption:
    return JsonLoaderOption(
        file_path=file_path,
    )


def create_yaml_loader_option(
    file_path: Path = Path("src"),
) -> YamlLoaderOption:
    return YamlLoaderOption(
        file_path=file_path,
    )


def create_toml_loader_option(
    file_path: Path = Path("src"),
) -> TomlLoaderOption:
    return TomlLoaderOption(
        file_path=file_path,
    )


def create_update_option(
    debug_info: UpdateDebugInfoOption = create_update_debug_info_option(),
    no_check_cache: bool = False,
    action: UpdateActionOption = create_update_action_option(),
) -> UpdateOption:
    return UpdateOption(
        debug_info=debug_info,
        no_check_cache=no_check_cache,
        action=action,
    )


def create_base_error(
    message: str = "test",
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> BaseError:
    return BaseError(
        message=message,
        context=context,
        details=details,
    )


def create_ai_text_part(
    type: Literal["text"] = "text",
    text: str = "test",
) -> AiTextPart:
    return AiTextPart(
        type=type,
        text=text,
    )


def create_message_schema(
    id: UUID = uuid4(),
    role: MessageRole = MessageRole.system,
    parts: tuple[MessagePart, ...] = (),
    created_at: datetime = datetime(2026, 11, 28),
) -> MessageSchema:
    return MessageSchema(
        id=id,
        role=role,
        parts=parts,
        created_at=created_at,
    )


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
) -> ForStatementAnalysis:
    return ForStatementAnalysis(
        kind=kind,
        target=target,
        iter=iter,
        body=body,
        orelse=orelse,
        type_comment=type_comment,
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
) -> WithStatementAnalysis:
    return WithStatementAnalysis(
        kind=kind,
        items=items,
        body=body,
        type_comment=type_comment,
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


def create_analysis_debug_info_option(
    dump_to_file: bool = False,
    keyword: str | None = None,
    trace: bool = False,
) -> AnalysisDebugInfoOption:
    return AnalysisDebugInfoOption(
        dump_to_file=dump_to_file,
        keyword=keyword,
        trace=trace,
    )


def create_analysis_option(
    debug_info: AnalysisDebugInfoOption = create_analysis_debug_info_option(),
    no_check_cache: bool = False,
) -> AnalysisOption:
    return AnalysisOption(
        debug_info=debug_info,
        no_check_cache=no_check_cache,
    )


def create_file_added(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    current: FileSnapshot = create_file_snapshot(),
    type: Literal["added"] = "added",
) -> FileAdded:
    return FileAdded(
        project_relative_path=project_relative_path,
        current=current,
        type=type,
    )


def create_file_updated(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    previous: FileSnapshot = create_file_snapshot(),
    current: FileSnapshot = create_file_snapshot(),
    type: Literal["updated"] = "updated",
) -> FileUpdated:
    return FileUpdated(
        project_relative_path=project_relative_path,
        previous=previous,
        current=current,
        type=type,
    )


def create_file_deleted(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    previous: FileSnapshot = create_file_snapshot(),
    type: Literal["deleted"] = "deleted",
) -> FileDeleted:
    return FileDeleted(
        project_relative_path=project_relative_path,
        previous=previous,
        type=type,
    )


def create_retry_parameter(
    error: AiError = create_ai_error(),
    attempt: int = 1,
    delay_milliseconds: int = 1,
) -> RetryParameter:
    return RetryParameter(
        error=error,
        attempt=attempt,
        delay_milliseconds=delay_milliseconds,
    )
