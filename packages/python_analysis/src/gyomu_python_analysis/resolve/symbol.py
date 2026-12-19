from gyomu_schema.schemas.python.class_analysis import ClassAnalysis
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.symbol import MemberAnalysis, SymbolAnalysis
from gyomu_schema.schemas.python.type_alias import TypeAliasAnalysis
from gyomu_schema.schemas.python.types import DeclarationIdentity
from gyomu_schema.schemas.python.variable import VariableAnalysis
from returns.result import Failure, Result, Success

from gyomu_python_analysis.error.resolve import ResolveError
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext


def resolve_workspace_symbol_analysis(
    declaration_identity: DeclarationIdentity,
    workspace_context: WorkspaceContext,
) -> Result[tuple[FileAnalysisContext, SymbolAnalysis] | None, ResolveError]:
    """Resolves workspace symbol analysis for a given declaration identity.

    Resolves the file analysis context and symbol analysis for a given declaration
    identity within the workspace.

    Args:
        declaration_identity (DeclarationIdentity): The declaration identity of the
            target symbol to resolve.
        workspace_context (WorkspaceContext): The workspace context containing project
            and file analysis information.

    Returns:
        Result[tuple[FileAnalysisContext, SymbolAnalysis] | None, ResolveError]: A
            Result containing a tuple of FileAnalysisContext and SymbolAnalysis, None if
            not found, or a ResolveError on failure.
    """

    find_result = resolve_workspace_symbol_or_method(
        declaration_identity=declaration_identity, workspace_context=workspace_context
    )
    record = find_result.unwrap()
    if record is not None:
        file_analysis_context, symbol, project_context = record
        if not isinstance(
            symbol,
            VariableAnalysis | ClassAnalysis | FunctionAnalysis | TypeAliasAnalysis,
        ):
            return Failure(
                ResolveError(
                    "target symbol is not Symbol",
                    reference=file_analysis_context.analysis.path,
                    details={
                        "project": project_context.config.name,
                        "target_identity": declaration_identity,
                    },
                )
            )
        return Success((file_analysis_context, symbol))
    else:
        return Success(None)


def resolve_workspace_symbol_or_method(
    declaration_identity: DeclarationIdentity,
    workspace_context: WorkspaceContext,
) -> Result[
    tuple[FileAnalysisContext, SymbolAnalysis | MemberAnalysis, ProjectContext] | None,
    ResolveError,
]:
    """Resolves workspace symbol analysis for a given declaration identity.

    Resolves the file analysis context and symbol analysis for a given declaration
    identity within the workspace.

    Args:
        declaration_identity (DeclarationIdentity): The declaration identity of the
            target symbol to resolve.
        workspace_context (WorkspaceContext): The workspace context containing project
            and file analysis information.

    Returns:
        Result[tuple[FileAnalysisContext, SymbolAnalysis] | None, ResolveError]: A
            Result containing a tuple of FileAnalysisContext and SymbolAnalysis, None if
            not found, or a ResolveError on failure.
    """
    module_path = declaration_identity.get_module_name()

    find_result = workspace_context.find_file_analysis_context(
        target_identity=declaration_identity
    )
    if isinstance(find_result, Failure):
        return find_result.alt(
            lambda error: ResolveError(
                "fail to find target file", reference=module_path
            ).chain(error)
        )
    record = find_result.unwrap()
    if record is not None:
        file_analysis_context, found_project = record
        symbol = file_analysis_context.metadata.symbols.get(declaration_identity)
        if symbol is None:
            return Failure(
                ResolveError(
                    "can not find symbol on the file",
                    reference=file_analysis_context.analysis.path,
                    details={
                        "project": found_project.config.name,
                        "target_symbol": declaration_identity.symbol_id,
                    },
                )
            )

        return Success((file_analysis_context, symbol, found_project))
    else:
        return Success(None)
