from os import stat_result

from gyomu_infra.filesystem.file_io import get_file_stat, read_json, write_json
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.symbol_index import FileSymbolIndex
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure, Result, Success

from gyomu_python_analysis.error.analysis import AnalysisError
from gyomu_python_analysis.project.context import ProjectContext


def _get_cache_path(
    context: ProjectContext, source_path: ProjectRelativePath
) -> FullPath:
    """Get the cache file path for a source file.

    Computes the full path for a module's analysis cache file.

    Args:
        context (ProjectContext): The project context.
        source_path (ProjectRelativePath): The source path relative to the project.

    Returns:
        FullPath: The full path to the cache file.
    """
    cache_root = context.project_root / ".gyomu" / "cache"
    return cache_root / f"{source_path}.json"


def _get_source_file_stat(
    context: ProjectContext, file_path: ProjectRelativePath
) -> Result[stat_result, AnalysisError]:
    source_file_path = context.project_root / file_path
    source_stat_result = get_file_stat(source_file_path)
    if isinstance(source_stat_result, Failure):
        return source_stat_result.alt(
            lambda error: AnalysisError(
                "fail to get source file stat",
                file_path=source_file_path,
                phase="source-file-load",
            ).chain(error)
        )
    source_stat = source_stat_result.unwrap()
    if source_stat is None:
        return Failure(
            AnalysisError(
                "fail to retrieve source file stat",
                file_path=source_file_path,
                phase="source-file-load",
            )
        )
    return Success(source_stat)


def create_symbol_index(
    context: ProjectContext,
    file_path: ProjectRelativePath,
    module_analysis: ModuleAnalysis,
) -> Result[FileSymbolIndex, AnalysisError]:
    cache_path = _get_cache_path(context, file_path)
    source_stat_result = _get_source_file_stat(context=context, file_path=file_path)
    if isinstance(source_stat_result, Failure):
        return source_stat_result
    source_stat = source_stat_result.unwrap()
    symbol_index = FileSymbolIndex(
        modified_time_ns=source_stat.st_mtime_ns,
        file_size=source_stat.st_size,
        symbol_names=tuple(symbol.name for symbol in module_analysis.symbols),
    )
    write_result = write_json(
        path=cache_path, value_type=FileSymbolIndex, value=symbol_index
    )
    if isinstance(write_result, Failure):
        return write_result.alt(
            lambda error: AnalysisError(
                "fail to save symbol index", file_path=cache_path, phase="analysis"
            ).chain(error)
        )
    return Success(symbol_index)


def load_symbol_index(
    context: ProjectContext,
    source_file_path: ProjectRelativePath,
) -> Result[FileSymbolIndex, AnalysisError]:
    cache_path = _get_cache_path(context, source_file_path)
    if not cache_path.exists():
        return Failure(
            AnalysisError(
                "Symbol index not found", file_path=cache_path, phase="analysis"
            )
        )
    read_result = read_json(path=cache_path, model_type=FileSymbolIndex)
    if isinstance(read_result, Failure):
        return read_result.alt(
            lambda error: AnalysisError(
                "fail to read and parse symbol index",
                file_path=cache_path,
                phase="analysis",
            ).chain(error)
        )
    file_symbol_index = read_result.unwrap()
    source_stat_result = _get_source_file_stat(
        context=context, file_path=source_file_path
    )
    if isinstance(source_stat_result, Failure):
        return source_stat_result
    source_stat = source_stat_result.unwrap()

    if (
        file_symbol_index.file_size != source_stat.st_size
        or file_symbol_index.modified_time_ns != source_stat.st_mtime_ns
    ):
        return Failure(
            AnalysisError(
                message="Symbol index is stale", file_path=cache_path, phase="analysis"
            )
        )
    return Success(file_symbol_index)
