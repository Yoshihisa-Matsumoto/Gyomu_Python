from pathlib import Path

from gyomu_python_analysis.analysis.symbol_index import (
    create_symbol_index,
    load_symbol_index,
)
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.python.symbol_index import FileSymbolIndex
from gyomu_schema.schemas.python.types import (
    ProjectRelativePath,
    PythonPath,
    SourceRelativePath,
)
from gyomu_schema.schemas.types import FullPath
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import build_project_context
from packages.schema.test_support.python_helpers import create_class_analysis


class TestCreateSymbolIndex:
    def test_creates_and_saves_symbol_index(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("class Foo: ...\n", encoding="utf-8")

        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=(create_class_analysis(name="Foo"),),
            name="foo",
            docstring=None,
        )

        result = create_symbol_index(
            context=context,
            file_path=ProjectRelativePath(Path("foo.py")),
            module_analysis=module_analysis,
        )

        expected = FileSymbolIndex(
            modified_time_ns=source_path.stat().st_mtime_ns,
            file_size=source_path.stat().st_size,
            symbol_names=("Foo",),
        )

        assert result == Success(expected)

        cache_path = tmp_path / ".gyomu" / "cache" / "foo.py.json"
        assert cache_path.exists()

        from gyomu_infra.filesystem.file_io import read_json

        read_result = read_json(path=cache_path, model_type=FileSymbolIndex)
        assert read_result == Success(expected)

    def test_when_source_file_stat_fails(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        file_path = ProjectRelativePath(Path("foo.py"))
        source_file_path = FullPath(tmp_path / "foo.py")

        error = OSError("Permission denied")
        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.get_file_stat",
            return_value=Failure(error),
        )

        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=(create_class_analysis(name="Foo"),),
            name="foo",
            docstring=None,
        )

        result = create_symbol_index(
            context=context,
            file_path=file_path,
            module_analysis=module_analysis,
        )

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.message == "fail to get source file stat"
        assert error.file_path == FullPath(tmp_path) / "foo.py"
        assert error.phase == "source-file-load"

    def test_when_source_file_stat_is_none(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )

        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.get_file_stat",
            return_value=Success(None),
        )

        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=(create_class_analysis(name="Foo"),),
            name="foo",
            docstring=None,
        )

        result = create_symbol_index(
            context=context,
            file_path=ProjectRelativePath(Path("foo.py")),
            module_analysis=module_analysis,
        )

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.message == "fail to retrieve source file stat"
        assert error.file_path == FullPath(tmp_path) / "foo.py"
        assert error.phase == "source-file-load"

    def test_when_saving_symbol_index_fails(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("class Foo: ...\n", encoding="utf-8")

        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.write_json",
            return_value=Failure(OSError("Permission denied")),
        )

        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=(create_class_analysis(name="Foo"),),
            name="foo",
            docstring=None,
        )

        result = create_symbol_index(
            context=context,
            file_path=ProjectRelativePath(Path("foo.py")),
            module_analysis=module_analysis,
        )

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.message == "fail to save symbol index"
        assert error.file_path == (
            FullPath(tmp_path) / ".gyomu" / "cache" / "foo.py.json"
        )
        assert error.phase == "analysis"

    def test_creates_symbol_index_without_symbols(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("# No symbols\n", encoding="utf-8")

        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("foo.py")),
            module_name=PythonPath("test.foo"),
            imports=tuple(),
            symbols=tuple(),
            name="foo",
            docstring=None,
        )

        result = create_symbol_index(
            context=context,
            file_path=ProjectRelativePath(Path("foo.py")),
            module_analysis=module_analysis,
        )

        expected = FileSymbolIndex(
            modified_time_ns=source_path.stat().st_mtime_ns,
            file_size=source_path.stat().st_size,
            symbol_names=tuple(),
        )

        assert result == Success(expected)

    def test_preserves_nested_source_path_in_cache_path(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        relative_path = ProjectRelativePath(Path("gyomu_schema/schemas/types.py"))
        source_path = tmp_path / relative_path
        source_path.parent.mkdir(parents=True)
        source_path.write_text("# Nested module\n", encoding="utf-8")

        module_analysis = ModuleAnalysis(
            path=SourceRelativePath(Path("types.py")),
            module_name=PythonPath("gyomu_schema.schemas.types"),
            imports=tuple(),
            symbols=tuple(),
            name="types",
            docstring=None,
        )

        result = create_symbol_index(
            context=context,
            file_path=relative_path,
            module_analysis=module_analysis,
        )

        expected = FileSymbolIndex(
            modified_time_ns=source_path.stat().st_mtime_ns,
            file_size=source_path.stat().st_size,
            symbol_names=tuple(),
        )

        assert result == Success(expected)
        assert (
            tmp_path / ".gyomu" / "cache" / "gyomu_schema" / "schemas" / "types.py.json"
        ).exists()


class TestLoadSymbolIndex:
    def test_when_cache_file_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )

        result = load_symbol_index(
            context=context,
            source_file_path=ProjectRelativePath(Path("foo.py")),
        )

        assert isinstance(result, Failure)

    def test_when_reading_cache_file_fails(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        cache_path = tmp_path / ".gyomu" / "cache" / "foo.py.json"
        cache_path.parent.mkdir(parents=True)
        cache_path.touch()

        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.read_json",
            return_value=Failure(OSError("Invalid JSON")),
        )

        result = load_symbol_index(
            context=context,
            source_file_path=ProjectRelativePath(Path("foo.py")),
        )

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.message == "fail to read and parse symbol index"
        assert error.file_path == (
            FullPath(tmp_path) / ".gyomu" / "cache" / "foo.py.json"
        )
        assert error.phase == "analysis"

    def test_when_source_file_stat_fails(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("class Foo: ...\n", encoding="utf-8")

        cache_path = tmp_path / ".gyomu" / "cache" / "foo.py.json"
        cache_path.parent.mkdir(parents=True)
        cache_path.write_text("{}", encoding="utf-8")

        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.read_json",
            return_value=Success(
                FileSymbolIndex(
                    modified_time_ns=source_path.stat().st_mtime_ns,
                    file_size=source_path.stat().st_size,
                    symbol_names=("Foo",),
                )
            ),
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.get_file_stat",
            return_value=Failure(OSError("Permission denied")),
        )

        result = load_symbol_index(
            context=context,
            source_file_path=ProjectRelativePath(Path("foo.py")),
        )

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.message == "fail to get source file stat"
        assert error.file_path == FullPath(tmp_path) / "foo.py"
        assert error.phase == "source-file-load"

    def test_when_symbol_index_is_stale(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("class Foo: ...\n", encoding="utf-8")
        cache_path = tmp_path / ".gyomu" / "cache" / "foo.py.json"
        cache_path.parent.mkdir(parents=True)
        cache_path.touch()
        cached_index = FileSymbolIndex(
            modified_time_ns=source_path.stat().st_mtime_ns,
            file_size=source_path.stat().st_size + 1,
            symbol_names=("Foo",),
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.read_json",
            return_value=Success(cached_index),
        )

        result = load_symbol_index(
            context=context,
            source_file_path=ProjectRelativePath(Path("foo.py")),
        )

        assert isinstance(result, Failure)

        error = result.failure()

        assert error.message == "Symbol index is stale"
        assert error.file_path == (
            FullPath(tmp_path) / ".gyomu" / "cache" / "foo.py.json"
        )
        assert error.phase == "analysis"

    def test_when_symbol_index_modified_time_is_stale(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("class Foo: ...\n", encoding="utf-8")

        source_stat = source_path.stat()
        cached_index = FileSymbolIndex(
            modified_time_ns=source_stat.st_mtime_ns + 1,
            file_size=source_stat.st_size,
            symbol_names=("Foo",),
        )
        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.read_json",
            return_value=Success(cached_index),
        )

        result = load_symbol_index(
            context=context,
            source_file_path=ProjectRelativePath(Path("foo.py")),
        )

        assert isinstance(result, Failure)

    def test_loads_valid_symbol_index(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        context = build_project_context(
            project_root=FullPath(tmp_path),
            source_root=ProjectRelativePath(Path("src")),
        )
        source_path = tmp_path / "foo.py"
        source_path.write_text("class Foo: ...\n", encoding="utf-8")

        source_stat = source_path.stat()
        expected = FileSymbolIndex(
            modified_time_ns=source_stat.st_mtime_ns,
            file_size=source_stat.st_size,
            symbol_names=("Foo",),
        )

        cache_path = tmp_path / ".gyomu" / "cache" / "foo.py.json"
        cache_path.parent.mkdir(parents=True)
        cache_path.touch()

        mocker.patch(
            "gyomu_python_analysis.analysis.symbol_index.read_json",
            return_value=Success(expected),
        )

        result = load_symbol_index(
            context=context,
            source_file_path=ProjectRelativePath(Path("foo.py")),
        )

        assert result == Success(expected)
