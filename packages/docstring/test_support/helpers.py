import ast
from collections.abc import Mapping
from dataclasses import dataclass
from difflib import unified_diff
from pathlib import Path
from typing import Literal

from griffe import Attribute, Class, Function, TypeAlias
from gyomu_ai_compiler.pipelines.docstring_update.schema.ai_plan import (
    ParamActionValue,
    RaiseActionValue,
    ReturnActionValue,
)
from gyomu_docstring.error.update import UpdateError, UpdatePhase
from gyomu_docstring.update.docstring.file_update_plan import (
    FileUpdatePlan,
    FileUpdatePlanEntry,
)
from gyomu_docstring.update.docstring.line import (
    DocstringBlank,
    DocstringSectionItem,
    DocstringText,
)
from gyomu_docstring.update.docstring.merge_plan import (
    ConflictType,
    MergeAction,
    MergeConflict,
    MergeDeleteAction,
    MergePlan,
    MergePlans,
    MergePreserveAction,
    ParamMergePlan,
    RaiseMergePlan,
)
from gyomu_docstring.update.docstring.rendered_symbol import RenderedSymbolDocstring
from gyomu_docstring.update.docstring.updated_docstring import UpdatedDocstring
from gyomu_docstring.update.internal.validate import InvalidResult, ValidResult
from gyomu_infra.logger import logger
from gyomu_python_analysis.analysis.analyzers.ast.symbol import (
    AstTargetSymbolType,
    get_ast_index,
)
from gyomu_python_analysis.analysis.analyzers.cls import analyze_class
from gyomu_python_analysis.analysis.analyzers.context import initialize_symbol_context
from gyomu_python_analysis.analysis.analyzers.functions import analyze_function
from gyomu_python_analysis.analysis.analyzers.type_alias import analyze_type_alias
from gyomu_python_analysis.analysis.analyzers.variables import analyze_variable
from gyomu_python_analysis.analysis.extract.symbols import _extract_imports
from gyomu_python_analysis.analysis.file.source_file_context import SourceFileContext
from gyomu_python_analysis.analysis.initialize import initialize_project_context
from gyomu_python_analysis.analysis.load import load_module
from gyomu_python_analysis.analysis.load_module import load_module_analysis
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_schema.schemas.python.class_analysis import (
    ClassAnalysis,
)
from gyomu_schema.schemas.python.docstring import DocstringAnalysis
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.import_analysis import ImportAnalysis
from gyomu_schema.schemas.python.location import SourceLocation
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.symbol import SymbolAnalysis
from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
    SymbolId,
)
from gyomu_schema.schemas.python.variable import VariableAnalysis
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure

from packages.schema.test_support.python_helpers import (
    create_declaration_identity,
    create_docstring_analysis,
    create_source_location,
)

FIXTURES_ROOT = FullPath(Path(__file__).parent / "fixtures")


def assert_text_file_equals(
    root_path: Path, source_path: Path, expected_path: Path
) -> None:
    actual_path = root_path / source_path
    expected_path = root_path / expected_path
    actual = actual_path.read_text(encoding="utf-8")
    expected = expected_path.read_text(encoding="utf-8")

    diff = "".join(
        unified_diff(
            expected.splitlines(keepends=True),
            actual.splitlines(keepends=True),
            fromfile=str(expected_path),
            tofile=str(actual_path),
        )
    )

    assert actual == expected, f"\n{diff}"


def _create_context() -> ProjectContext:
    return initialize_project_context(
        project_root=FIXTURES_ROOT,
        source_root=ProjectRelativePath(Path("src")),
    ).unwrap()


# def create_declaration_identity(id: str) -> DeclarationIdentity:
#     return DeclarationIdentity(
#         symbol_id=SymbolId(id),
#         declaration_id=DeclarationId("."),
#     )


# def create_location(
#     start_offset: int = 0,
#     end_offset: int = 0,
#     start_line: int = 1,
#     start_column: int = 0,
#     end_line: int = 1,
#     end_column: int = 0,
# ) -> SourceLocation:
#     return SourceLocation(
#         start_line=start_line,
#         start_offset=start_offset,
#         end_line=end_line,
#         end_offset=end_offset,
#         start_column=start_column,
#         end_column=end_column,
#     )


_default_identity = DeclarationIdentity(
    symbol_id=SymbolId("test.User"),
    declaration_id=DeclarationId("."),
)


def create_entry(
    start_offset: int = 0,
    end_offset: int = 0,
    identity: DeclarationIdentity = _default_identity,
    new_text: str = "",
) -> FileUpdatePlanEntry:

    return FileUpdatePlanEntry(
        identity=identity,
        location=create_source_location(
            start_offset=start_offset, end_offset=end_offset
        ),
        new_text=new_text,
    )


def create_rendered_docstring(
    docstring: str | None,
    start_offset: int = 0,
    end_offset: int = 0,
    identity: DeclarationIdentity = _default_identity,
) -> RenderedSymbolDocstring:
    return RenderedSymbolDocstring(
        identity=identity,
        docstring=docstring,
        location=create_source_location(
            start_offset=start_offset, end_offset=end_offset
        ),
    )


# def create_type_alias_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_func",
#     identity: DeclarationIdentity | None = None,
# ) -> TypeAliasAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return TypeAliasAnalysis(
#         name=name,
#         docstring=None,
#         identity=identity,
#         decorators=tuple(),
#         dependencies=tuple(),
#         indent=indent,
#         kind=DeclarationKind.TYPEALIAS,
#         visibility=Visibility.PUBLIC,
#         location=location,
#         alias_type=None,
#     )


# def create_class_type_alias_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_func",
#     identity: DeclarationIdentity | None = None,
# ) -> ClassTypeAliasAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return ClassTypeAliasAnalysis(
#         name=name,
#         docstring=None,
#         identity=identity,
#         decorators=tuple(),
#         indent=indent,
#         kind=DeclarationKind.TYPEALIAS,
#         visibility=Visibility.PUBLIC,
#         location=location,
#         alias_type=None,
#     )


# def create_variable_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_func",
#     identity: DeclarationIdentity | None = None,
# ) -> VariableAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return VariableAnalysis(
#         name=name,
#         docstring=None,
#         identity=identity,
#         decorators=tuple(),
#         dependencies=tuple(),
#         indent=indent,
#         kind=DeclarationKind.VARIABLE,
#         visibility=Visibility.PUBLIC,
#         location=location,
#         type=None,
#         value_source=None,
#         value_expression=None,
#         pydantic=None,
#     )


# def create_class_variable_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_func",
#     identity: DeclarationIdentity | None = None,
# ) -> ClassVariableAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return ClassVariableAnalysis(
#         name=name,
#         docstring=None,
#         identity=identity,
#         decorators=tuple(),
#         indent=indent,
#         kind=DeclarationKind.VARIABLE,
#         visibility=Visibility.PUBLIC,
#         location=location,
#         type=None,
#         value_source=None,
#         value_expression=None,
#         pydantic=None,
#     )


# def create_function_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_func",
#     identity: DeclarationIdentity | None = None,
#     docstring: DocstringAnalysis | None = None,
#     dependencies: tuple[DependencyAnalysis, ...] = tuple(),
# ) -> FunctionAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return FunctionAnalysis(
#         name=name,
#         docstring=docstring,
#         identity=identity,
#         decorators=tuple(),
#         dependencies=dependencies,
#         indent=indent,
#         is_async=False,
#         kind=DeclarationKind.FUNCTION,
#         parameters=tuple(),
#         return_type=None,
#         visibility=Visibility.PUBLIC,
#         location=location,
#     )


# def create_method_analysis(
#     indent: int | None,
#     location: SourceLocation | None,
#     name: str = "test_func",
#     identity: DeclarationIdentity | None = None,
#     docstring: DocstringAnalysis | None = None,
# ) -> MethodAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return MethodAnalysis(
#         name=name,
#         docstring=docstring,
#         identity=identity,
#         decorators=tuple(),
#         indent=indent,
#         is_async=False,
#         kind=DeclarationKind.METHOD,
#         parameters=tuple(),
#         return_type=None,
#         visibility=Visibility.PUBLIC,
#         location=location,
#     )


# def create_class_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_class",
#     identity: DeclarationIdentity | None = None,
#     methods: tuple[MethodAnalysis, ...] = tuple(),
#     variables: tuple[ClassVariableAnalysis, ...] = tuple(),
#     type_aliases: tuple[ClassTypeAliasAnalysis, ...] = tuple(),
#     inner_classes: tuple[InnerClassAnalysis, ...] = tuple(),
# ) -> ClassAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return ClassAnalysis(
#         name=name,
#         docstring=None,
#         identity=identity,
#         decorators=tuple(),
#         dependencies=tuple(),
#         indent=indent,
#         kind=DeclarationKind.CLASS,
#         bases=tuple(),
#         visibility=Visibility.PUBLIC,
#         location=location,
#         methods=methods,
#         variables=variables,
#         type_aliases=type_aliases,
#         inner_classes=inner_classes,
#     )


# def create_inner_class_analysis(
#     indent: int,
#     location: SourceLocation,
#     name: str = "test_class",
#     identity: DeclarationIdentity | None = None,
#     methods: tuple[MethodAnalysis, ...] = tuple(),
# ) -> InnerClassAnalysis:
#     if identity is None:
#         identity = create_declaration_identity(name)
#     return InnerClassAnalysis(
#         name=name,
#         docstring=None,
#         identity=identity,
#         decorators=tuple(),
#         indent=indent,
#         kind=DeclarationKind.CLASS,
#         bases=tuple(),
#         visibility=Visibility.PUBLIC,
#         location=location,
#         methods=methods,
#         variables=tuple(),
#         type_aliases=tuple(),
#         inner_classes=tuple(),
#     )


# def create_file_analysis_context(
#     symbol: SymbolAnalysis | MemberAnalysis | None = None,
#     symbol2: SymbolAnalysis | MemberAnalysis | None = None,
#     symbol3: SymbolAnalysis | MemberAnalysis | None = None,
# ) -> FileAnalysisContext:
#     symbols: dict[DeclarationIdentity, SymbolAnalysis | MemberAnalysis]
#     symbols = dict([(symbol.identity, symbol)]) if symbol else dict()
#     analysis_symbols: list[SymbolAnalysis] = []
#     if isinstance(
#         symbol, VariableAnalysis | ClassAnalysis | FunctionAnalysis
#  | TypeAliasAnalysis
#     ):
#         analysis_symbols.append(symbol)
#     if symbol2:
#         symbols[symbol2.identity] = symbol2
#         if isinstance(
#             symbol2,
#             VariableAnalysis | ClassAnalysis | FunctionAnalysis | TypeAliasAnalysis,
#         ):
#             analysis_symbols.append(symbol2)
#     if symbol3:
#         symbols[symbol3.identity] = symbol3
#         if isinstance(
#             symbol3,
#             VariableAnalysis | ClassAnalysis | FunctionAnalysis | TypeAliasAnalysis,
#         ):
#             analysis_symbols.append(symbol3)
#     return FileAnalysisContext(
#         metadata=FileAnalysisMetadata(parsed_docstring=dict(), symbols=symbols),
#         analysis=ModuleAnalysis(
#             path=SourceRelativePath(Path(".")),
#             name="test",
#             module_name=PythonPath(""),
#             docstring=None,
#             imports=tuple(),
#             symbols=tuple(analysis_symbols),
#         ),
#     )


# def create_docstring(
#     summary: str | None = None,
#     description: str | None = None,
#     location: SourceLocation | None = None,
#     sections: tuple[DocstringSection, ...] = tuple(),
# ) -> DocstringAnalysis:
#     return DocstringAnalysis(
#         raw="",
#         summary=summary,
#         description=description,
#         location=location if location is not None else create_location(),
#         style=DocstringStyle.GOOGLE,
#         indent=0,
#         sections=sections,
#     )


@dataclass
class BaseContext:
    project: ProjectContext
    source: SourceFileContext


class AnalysisTestBase:
    def _analyze_module_base(self, file_name: PythonPath) -> ModuleAnalysis:
        context = self._read_module_fixture(file_name)
        result = load_module_analysis(context.project, file_name)
        if isinstance(result, Failure):
            raise result.failure()

        return result.unwrap()[0]

    def _analyze_typealias_bases(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> TypeAliasAnalysis:
        symbol, source_lines, _, _ = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, TypeAlias)
        return analyze_type_alias(
            alias=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
        )

    def _analyze_function_base(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> FunctionAnalysis:
        symbol, source_lines, target_ast, _ = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, Function)
        assert isinstance(target_ast, ast.FunctionDef | ast.AsyncFunctionDef)

        return analyze_function(
            func=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
            ast_func=target_ast,
        )

    def _analyze_variable_base(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> VariableAnalysis:
        symbol, source_lines, target_ast, imported = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, Attribute)
        return analyze_variable(
            variable=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
            ast_symbol=target_ast,
            imported=imported,
        )

    def _analyze_class_base(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> ClassAnalysis:
        symbol, source_lines, target_ast, imported = self._analyze_symbol(
            file_name, symbol_name, dump_required
        )
        assert isinstance(symbol, Class)
        assert isinstance(target_ast, ast.ClassDef)
        return analyze_class(
            cls=symbol,
            name=symbol_name,
            context=initialize_symbol_context(
                module_name=file_name, name=symbol_name, source_lines=source_lines
            ),
            ast=target_ast,
            imported=imported,
        )

    def _analyze_symbol(
        self, file_name: PythonPath, symbol_name: str, dump_required: bool = False
    ) -> tuple[
        SymbolAnalysis,
        list[str],
        AstTargetSymbolType | None,
        tuple[ImportAnalysis, ...],
    ]:
        module_name = file_name
        context = self._read_module_fixture(module_name)

        module = context.source.module
        symbol = module[symbol_name]

        if dump_required:
            logger.info(symbol.as_dict())

        source_full_path = (
            context.project.project_root
            / context.project.source_root
            / context.source.path
        )
        source = source_full_path.read_text(
            encoding="utf-8",
        )
        source_lines = source.splitlines(keepends=True)

        index = None
        ast = get_ast_index(index, source, module_name)
        target_ast = None
        for key in ast:
            if key.name == symbol_name:
                target_ast = ast[key]

        imported = _extract_imports(
            module=module, source=source, source_lines=source_lines
        )

        return symbol, source_lines, target_ast, tuple(imported)

    def _read_module_fixture(self, module_path: PythonPath) -> BaseContext:
        context = _create_context()
        # search_path = context.project_root / context.source_root
        # print("search:", search_path)
        # print("modulePath:", modulePath)

        # loader = GriffeLoader(
        #     search_paths=[search_path],
        # )
        # module = loader.load(modulePath)
        # if isinstance(module, Module):
        #     print("location:", module.filepath)
        #     return module
        # raise ValueError("Invalid:")
        result = load_module(context, module_path)

        source_file_context = result.unwrap()

        return BaseContext(project=context, source=source_file_context)


def create_updated_docstring(
    identity: DeclarationIdentity = create_declaration_identity(),
    docstring: DocstringAnalysis = create_docstring_analysis(),
) -> UpdatedDocstring:
    return UpdatedDocstring(
        identity=identity,
        docstring=docstring,
    )


def create_file_update_plan_entry(
    identity: DeclarationIdentity = create_declaration_identity(),
    location: SourceLocation = create_source_location(),
    new_text: str = "test",
) -> FileUpdatePlanEntry:
    return FileUpdatePlanEntry(
        identity=identity,
        location=location,
        new_text=new_text,
    )


def create_file_update_plan(
    items: tuple[FileUpdatePlanEntry, ...] = (),
) -> FileUpdatePlan:
    return FileUpdatePlan(
        items=items,
    )


def create_rendered_symbol_docstring(
    identity: DeclarationIdentity = create_declaration_identity(),
    docstring: str | None = "test",
    location: SourceLocation = create_source_location(),
) -> RenderedSymbolDocstring:
    return RenderedSymbolDocstring(
        identity=identity,
        docstring=docstring,
        location=location,
    )


def create_update_error(
    message: str = "test",
    file_path: PythonPath = PythonPath("test::Test"),
    phase: UpdatePhase = "update",
    identity: DeclarationIdentity | None = create_declaration_identity(),
    details: Mapping[str, object] | None = None,
) -> UpdateError:
    return UpdateError(
        message=message,
        file_path=file_path,
        phase=phase,
        identity=identity,
        details=details,
    )


def create_valid_result() -> ValidResult:
    return ValidResult()


def create_invalid_result(
    diff: tuple[DeclarationIdentity, ...] = (),
) -> InvalidResult:
    return InvalidResult(
        diff=diff,
    )


def create_docstring_text(
    text: str = "test",
    type: Literal["text"] = "text",
) -> DocstringText:
    return DocstringText(
        text=text,
        type=type,
    )


def create_docstring_blank(
    type: Literal["blank"] = "blank",
) -> DocstringBlank:
    return DocstringBlank(
        type=type,
    )


def create_docstring_section_item(
    text: str = "test",
    type: Literal["section"] = "section",
) -> DocstringSectionItem:
    return DocstringSectionItem(
        text=text,
        type=type,
    )


def create_merge_delete_action(
    type: Literal["delete"] = "delete",
) -> MergeDeleteAction:
    return MergeDeleteAction(
        type=type,
    )


def create_merge_preserve_action(
    type: Literal["preserve"] = "preserve",
) -> MergePreserveAction:
    return MergePreserveAction(
        type=type,
    )


def create_raise_merge_plan(
    exception_type: str = "test",
    action: MergeAction[RaiseActionValue] = create_merge_preserve_action(),
) -> RaiseMergePlan:
    return RaiseMergePlan(
        exception_type=exception_type,
        action=action,
    )


def create_param_merge_plan(
    name: str = "test",
    sort_order: int = 1,
    action: MergeAction[ParamActionValue] = create_merge_preserve_action(),
) -> ParamMergePlan:
    return ParamMergePlan(
        name=name,
        sort_order=sort_order,
        action=action,
    )


def create_merge_conflict(
    symbol: str = "test",
    type: ConflictType = ConflictType.STRUCTURAL_MISMATCH,
    message: str = "test",
) -> MergeConflict:
    return MergeConflict(
        symbol=symbol,
        type=type,
        message=message,
    )


def create_merge_plan(
    identity: DeclarationIdentity = create_declaration_identity(),
    summary: MergeAction[str] = create_merge_preserve_action(),
    description: MergeAction[str] | None = None,
    params: tuple[ParamMergePlan, ...] = (),
    returns: MergeAction[ReturnActionValue] | None = None,
    raises: tuple[RaiseMergePlan, ...] = (),
) -> MergePlan:
    return MergePlan(
        identity=identity,
        summary=summary,
        description=description,
        params=params,
        returns=returns,
        raises=raises,
    )


def create_merge_plans(
    plans: tuple[MergePlan, ...] = (),
) -> MergePlans:
    return MergePlans(
        plans=plans,
    )
