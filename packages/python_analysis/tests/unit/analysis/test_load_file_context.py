from pathlib import Path

from gyomu_python_analysis.analysis.load_file_context import (
    load_file_analysis_context,
    load_file_analysis_context_and_index,
)
from gyomu_python_analysis.error.analysis import AnalysisError
from gyomu_python_analysis.project.context import ProjectContext, PyProjectConfig
from gyomu_schema.schemas.python.file_analysis import FileAnalysisMetadata
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.symbol_index import FileSymbolIndex
from gyomu_schema.schemas.python.types import (
    ProjectRelativePath,
    PythonPath,
    SourceRelativePath,
    WorkspaceRelativePath,
)
from gyomu_schema.schemas.types import FullPath
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    MONOREPO_FIXTURES_ROOT,
    create_analysis_error,
)
from packages.schema.test_support.python_helpers import create_file_symbol_index

config = PyProjectConfig(
    path=WorkspaceRelativePath(Path(".")),
    name="test",
    version="0.1",
    description=None,
    formatter_line_length=88,
    _toml_data={},
)


class TestLoadFileAnalysisContextAndIndex:
    def test_returns_failure_when_get_module_analysis_fails(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        context = ProjectContext(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
            config=config,
        )
        error = AnalysisError(
            message="failed to load module",
            file_path=PythonPath("foo"),
            phase="source-file-load",
        )
        failure = Failure(error)

        get_module_analysis_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.get_module_analysis",
            return_value=failure,
        )
        create_metadata_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context"
            ".create_file_analysis_metadata",
        )

        file_path = ProjectRelativePath(Path("foo.py"))

        result = load_file_analysis_context_and_index(context, file_path)

        assert result == failure
        get_module_analysis_mock.assert_called_once_with(context, file_path, None)
        create_metadata_mock.assert_not_called()

    def test_creates_file_analysis_context(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        context = ProjectContext(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
            config=config,
        )
        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=tuple(),
            name="foo",
            docstring=None,
        )
        source_lines: list[str] = []
        metadata = FileAnalysisMetadata(
            parsed_docstring={},
            symbols={},
        )

        get_module_analysis_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.get_module_analysis",
            return_value=Success((module_analysis, source_lines)),
        )
        create_metadata_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context"
            ".create_file_analysis_metadata",
            return_value=metadata,
        )
        symbol_index: FileSymbolIndex = create_file_symbol_index()
        create_symbol_index_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.create_symbol_index",
            return_value=Success(symbol_index),
        )

        file_path = ProjectRelativePath(Path("foo.py"))

        result = load_file_analysis_context_and_index(context, file_path)

        assert isinstance(result, Success)

        file_analysis_context, symbol_index_result = result.unwrap()

        assert file_analysis_context.analysis is module_analysis
        assert file_analysis_context.metadata is metadata
        assert symbol_index_result is symbol_index

        get_module_analysis_mock.assert_called_once_with(context, file_path, None)
        create_metadata_mock.assert_called_once_with(module_analysis)
        create_symbol_index_mock.assert_called_once_with(
            context=context, file_path=file_path, module_analysis=module_analysis
        )

    def test_failure_when_create_symbol_index_fails(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        context = ProjectContext(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
            config=config,
        )
        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=tuple(),
            name="foo",
            docstring=None,
        )
        source_lines: list[str] = []
        metadata = FileAnalysisMetadata(
            parsed_docstring={},
            symbols={},
        )
        error = create_analysis_error()

        mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.get_module_analysis",
            return_value=Success((module_analysis, source_lines)),
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context"
            ".create_file_analysis_metadata",
            return_value=metadata,
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.create_symbol_index",
            return_value=Failure(error),
        )

        file_path = ProjectRelativePath(Path("foo.py"))

        result = load_file_analysis_context_and_index(context, file_path)

        assert isinstance(result, Failure)
        assert result.failure() is error


class TestLoadFileAnalysisContext:
    def test_returns_failure_when_get_module_analysis_fails(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        context = ProjectContext(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
            config=config,
        )
        error = AnalysisError(
            message="failed to load module",
            file_path=PythonPath("foo"),
            phase="source-file-load",
        )
        failure = Failure(error)

        get_module_analysis_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.get_module_analysis",
            return_value=failure,
        )
        create_metadata_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context"
            ".create_file_analysis_metadata",
        )

        file_path = ProjectRelativePath(Path("foo.py"))

        result = load_file_analysis_context(context, file_path)

        assert result == failure
        get_module_analysis_mock.assert_called_once_with(context, file_path, None)
        create_metadata_mock.assert_not_called()

    def test_creates_file_analysis_context(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        context = ProjectContext(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
            config=config,
        )
        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=tuple(),
            name="foo",
            docstring=None,
        )
        source_lines: list[str] = []
        metadata = FileAnalysisMetadata(
            parsed_docstring={},
            symbols={},
        )

        get_module_analysis_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.get_module_analysis",
            return_value=Success((module_analysis, source_lines)),
        )
        create_metadata_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context"
            ".create_file_analysis_metadata",
            return_value=metadata,
        )
        create_symbol_index_mock = mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.create_symbol_index",
            return_value=Success(None),
        )

        file_path = ProjectRelativePath(Path("foo.py"))

        result = load_file_analysis_context(context, file_path)

        assert isinstance(result, Success)

        file_analysis_context = result.unwrap()

        assert file_analysis_context.analysis is module_analysis
        assert file_analysis_context.metadata is metadata

        get_module_analysis_mock.assert_called_once_with(context, file_path, None)
        create_metadata_mock.assert_called_once_with(module_analysis)
        create_symbol_index_mock.assert_called_once_with(
            context=context, file_path=file_path, module_analysis=module_analysis
        )

    def test_failure_when_create_symbol_index_fails(
        self,
        mocker: MockerFixture,
        tmp_path: Path,
    ) -> None:
        context = ProjectContext(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
            config=config,
        )
        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=tuple(),
            name="foo",
            docstring=None,
        )
        source_lines: list[str] = []
        metadata = FileAnalysisMetadata(
            parsed_docstring={},
            symbols={},
        )
        error = create_analysis_error()

        mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.get_module_analysis",
            return_value=Success((module_analysis, source_lines)),
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context"
            ".create_file_analysis_metadata",
            return_value=metadata,
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.load_file_context.create_symbol_index",
            return_value=Failure(error),
        )

        file_path = ProjectRelativePath(Path("foo.py"))

        result = load_file_analysis_context(context, file_path)

        assert isinstance(result, Failure)
        assert result.failure() is error

    def test_load_test_support_module(self) -> None:

        context = ProjectContext(
            project_root=MONOREPO_FIXTURES_ROOT,
            source_root=ProjectRelativePath(Path(".")),
            config=config,
        )
        result = load_file_analysis_context(
            context,
            ProjectRelativePath(
                Path("packages") / "project_b" / "test_support" / "helpers.py"
            ),
        )
        assert isinstance(result, Success)
        print(result.unwrap())
