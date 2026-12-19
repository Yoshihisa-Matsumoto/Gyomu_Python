from pathlib import Path
from typing import Literal

from gyomu_schema.schemas.config.test.file_mappings import (
    IndependentTestFile,
    IndependentTestFiles,
    SourceFileMapping,
    SourceFileMappings,
    TestFileConfiguration,
    TestFileMapping,
    TestFileMappingCriteriaForMethods,
    TestFileMappingCriteriaForSymbols,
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
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SourceRelativePath,
    SymbolId,
)

from packages.schema.test_support.python_helpers import (
    simple_create_declaration_identity,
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


def create_none_parameter(
    kind: Literal[ParameterExpressionType.NONE] = ParameterExpressionType.NONE,
) -> NoneParameter:
    return NoneParameter(
        kind=kind,
    )


def create_literal_parameter(
    kind: Literal[ParameterExpressionType.LITERAL] = ParameterExpressionType.LITERAL,
    value: str | bytes | bool | int | float | complex | None = None,
) -> LiteralParameter:
    return LiteralParameter(
        kind=kind,
        value=value,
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


def create_test_file_mapping_criteria_for_symbols(
    target_symbol_ids: tuple[SymbolId, ...] = (),
) -> TestFileMappingCriteriaForSymbols:
    return TestFileMappingCriteriaForSymbols(
        target_symbol_ids=target_symbol_ids,
    )


def create_test_file_mapping(
    file: Path = Path("test_sample.py"),
    criteria: TestFileMappingCriteriaForSymbols
    | TestFileMappingCriteriaForMethods = create_test_file_mapping_criteria_for_symbols(),
) -> TestFileMapping:
    return TestFileMapping(
        file=file,
        criteria=criteria,
    )


def create_source_file_mapping(
    source_file_path: SourceRelativePath = SourceRelativePath(Path("src")),
    test_files_by_mode: dict[
        Literal["unit", "integration"], tuple[TestFileMapping, ...]
    ] = {"unit": (create_test_file_mapping(),)},
) -> SourceFileMapping:
    return SourceFileMapping(
        source_file_path=source_file_path,
        test_files_by_mode=test_files_by_mode,
    )


def create_source_file_mappings(
    mappings: tuple[SourceFileMapping, ...] = (),
) -> SourceFileMappings:
    return SourceFileMappings(
        mappings=mappings,
    )


def create_test_file_mapping_criteria_for_methods(
    target_symbol_id: SymbolId = SymbolId("test::Test"),
    target_declaration_ids: tuple[DeclarationId, ...] = (),
) -> TestFileMappingCriteriaForMethods:
    return TestFileMappingCriteriaForMethods(
        target_symbol_id=target_symbol_id,
        target_declaration_ids=target_declaration_ids,
    )


def create_independent_test_file(
    test_file_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
) -> IndependentTestFile:
    return IndependentTestFile(
        test_file_path=test_file_path,
    )


def create_independent_test_files(
    files: tuple[IndependentTestFile, ...] = (),
) -> IndependentTestFiles:
    return IndependentTestFiles(
        files=files,
    )


def create_test_file_configuration(
    source_file_mappings: SourceFileMappings | None = create_source_file_mappings(),
    independent_test_files: IndependentTestFiles
    | None = create_independent_test_files(),
    excluded_unit_test_targets: tuple[DeclarationIdentity, ...] | None = None,
) -> TestFileConfiguration:
    return TestFileConfiguration(
        source_file_mappings=source_file_mappings,
        independent_test_files=independent_test_files,
        excluded_unit_test_targets=excluded_unit_test_targets,
    )
