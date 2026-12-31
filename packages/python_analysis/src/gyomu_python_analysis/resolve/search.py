from gyomu_schema.schemas.python.symbol import SymbolAnalysis
from returns.result import Failure, Result, Success

from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.error.resolve import ResolveError
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext


def find_project_symbols_by_name(
    name: str,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext | None,
) -> Result[tuple[SymbolAnalysis, ...], ResolveError]:
    symbol_index_result = workspace_context.get_project_symbol_index(
        project_context=project_context
    )
    if isinstance(symbol_index_result, Failure):
        return symbol_index_result.alt(
            lambda error: ResolveError(
                "fail to retrieve symbol index", reference=name
            ).chain(error)
        )
    symbols: list[SymbolAnalysis] = []
    for project_symbol_index in symbol_index_result.unwrap():
        files = project_symbol_index.find_files(symbol_name=name)
        for file_path in files:
            load_result = load_file_analysis_context(
                context=project_symbol_index.project_context, file_path=file_path
            )
            if isinstance(load_result, Failure):
                return load_result.alt(
                    lambda error, file_path=file_path: ResolveError(
                        "fail to load file", reference=file_path
                    ).chain(error)
                )
            file_analysis = load_result.unwrap()
            target_symbol = next(
                (
                    symbol
                    for symbol in file_analysis.analysis.symbols
                    if symbol.name == name
                ),
                None,
            )
            if target_symbol is not None:
                symbols.append(target_symbol)
    return Success(tuple(symbols))
