from gyomu_schema.option.analysis import AnalysisOption
from gyomu_schema.schemas.python.file_analysis import (
    FileAnalysisContext,
)
from gyomu_schema.schemas.python.symbol_index import FileSymbolIndex
from gyomu_schema.schemas.python.types import ProjectRelativePath
from returns.result import Failure, Result, Success

from gyomu_python_analysis.analysis.get_module import get_module_analysis
from gyomu_python_analysis.analysis.metadata import create_file_analysis_metadata
from gyomu_python_analysis.analysis.symbol_index import create_symbol_index
from gyomu_python_analysis.error.analysis import AnalysisError
from gyomu_python_analysis.project.context import ProjectContext


def load_file_analysis_context_and_index(
    context: ProjectContext,
    file_path: ProjectRelativePath,
    option: AnalysisOption | None = None,
) -> Result[tuple[FileAnalysisContext, FileSymbolIndex], AnalysisError]:
    module_analysis_result = get_module_analysis(context, file_path, option)
    if isinstance(module_analysis_result, Failure):
        return module_analysis_result
    module_analysis, source_lines = module_analysis_result.unwrap()
    metadata = create_file_analysis_metadata(module_analysis)
    cache_result = create_symbol_index(
        context=context, file_path=file_path, module_analysis=module_analysis
    )
    if isinstance(cache_result, Failure):
        return cache_result
    return Success(
        (
            FileAnalysisContext(
                metadata=metadata, analysis=module_analysis, source_lines=source_lines
            ),
            cache_result.unwrap(),
        )
    )


def load_file_analysis_context(
    context: ProjectContext,
    file_path: ProjectRelativePath,
    option: AnalysisOption | None = None,
) -> Result[FileAnalysisContext, AnalysisError]:
    """Loads the file analysis context for a given project file.

    Args:
        context (ProjectContext): The project context.
        file_path (ProjectRelativePath): The relative path of the file to load.
        option (AnalysisOption | None): Optional analysis options.

    Returns:
        Result[FileAnalysisContext, AnalysisError]: A Result containing the
            FileAnalysisContext on success or an AnalysisError on failure.
    """
    return load_file_analysis_context_and_index(
        context=context, file_path=file_path, option=option
    ).map(lambda result: result[0])
