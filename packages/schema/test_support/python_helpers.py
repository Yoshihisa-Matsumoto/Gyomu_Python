from collections.abc import Sequence
from pathlib import Path
from typing import Literal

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
    PythonPath,
    SourceRelativePath,
    SymbolId,
)
from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.schemas.python.visibility import Visibility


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


def create_py_project_toml(
    name: str = "test",
    version: str = "test",
) -> PyProjectToml:
    return PyProjectToml(
        name=name,
        version=version,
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
