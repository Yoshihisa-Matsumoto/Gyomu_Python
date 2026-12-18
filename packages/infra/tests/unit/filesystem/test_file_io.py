from pathlib import Path

from gyomu_infra.filesystem.file_io import (
    copy_file,
    create_temp_file,
    delete_file,
    ensure_directory,
    enumerate_files,
    get_file_stat,
    move_file,
    read_json,
    read_json_data,
    read_source_text,
    read_text,
    read_yaml,
    write_json,
    write_text,
)
from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.types import FullPath
from pydantic import BaseModel
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.schema.test_support.helpers import create_gyomu_io_error


class TestEnsureDirectory:
    def test_creates_directory(self, tmp_path: Path) -> None:
        path = tmp_path / "cache"

        result = ensure_directory(path)

        assert result == Success(None)
        assert path.is_dir()

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        path = tmp_path / "cache" / "nested"

        result = ensure_directory(path)

        assert result == Success(None)
        assert path.is_dir()

    def test_succeeds_when_directory_already_exists(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "cache"
        path.mkdir()

        result = ensure_directory(path)

        assert result == Success(None)
        assert path.is_dir()

    def test_returns_failure_when_path_is_file(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "cache"
        path.write_text("content")

        result = ensure_directory(path)

        assert isinstance(result, Failure)
        error = result.failure()

        assert isinstance(error, GyomuIoError)
        assert error.layer == IOLayer.FILESYSTEM
        assert error.operation == IOOperation.WRITE
        assert error.target == str(path)


class TestReadText:
    def test_reads_text(self, tmp_path: Path) -> None:
        path = tmp_path / "example.txt"
        path.write_text("Hello, Gyomu!", encoding="utf-8")

        result = read_text(path)

        assert result == Success("Hello, Gyomu!")

    def test_returns_failure_when_file_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "missing.txt"

        result = read_text(path)

        assert isinstance(result, Failure)

        error = result.failure()
        assert isinstance(error, GyomuIoError)
        assert error.layer == IOLayer.FILESYSTEM
        assert error.operation == IOOperation.READ
        assert error.target == str(path)


class TestWriteText:
    def test_writes_text(self, tmp_path: Path) -> None:
        path = tmp_path / "example.txt"

        result = write_text(path, "Hello, Gyomu!")

        assert result == Success(None)
        assert path.read_text(encoding="utf-8") == "Hello, Gyomu!"

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        path = tmp_path / "cache" / "nested" / "example.txt"

        result = write_text(path, "Hello, Gyomu!")

        assert result == Success(None)
        assert path.read_text(encoding="utf-8") == "Hello, Gyomu!"

    def test_does_not_create_parent_when_disabled(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "cache" / "example.txt"

        result = write_text(
            path,
            "Hello, Gyomu!",
            create_parent=False,
        )

        assert isinstance(result, Failure)

        error = result.failure()
        assert isinstance(error, GyomuIoError)
        assert error.operation == IOOperation.WRITE
        assert not path.exists()

    def test_overwrites_existing_file(self, tmp_path: Path) -> None:
        path = tmp_path / "example.txt"
        path.write_text("old", encoding="utf-8")

        result = write_text(path, "new")

        assert result == Success(None)
        assert path.read_text(encoding="utf-8") == "new"


class ExampleModel(BaseModel):
    name: str
    value: int


class TestWriteJson:
    def test_writes_model_as_json(self, tmp_path: Path) -> None:
        path = tmp_path / "example.json"
        value = ExampleModel(name="example", value=42)

        result = write_json(path, value, ExampleModel)

        assert result == Success(None)
        assert path.exists()
        assert (
            ExampleModel.model_validate_json(
                path.read_text(encoding="utf-8"),
            )
            == value
        )

    def test_creates_parent_directories(self, tmp_path: Path) -> None:
        path = tmp_path / "cache" / "nested" / "example.json"
        value = ExampleModel(name="example", value=42)

        result = write_json(path, value, ExampleModel)

        assert result == Success(None)
        assert path.exists()

    def test_overwrites_existing_file(self, tmp_path: Path) -> None:
        path = tmp_path / "example.json"

        write_json(path, ExampleModel(name="old", value=1), ExampleModel)

        result = write_json(path, ExampleModel(name="new", value=2), ExampleModel)

        assert result == Success(None)
        assert ExampleModel.model_validate_json(
            path.read_text(encoding="utf-8"),
        ) == ExampleModel(name="new", value=2)


class TestReadJson:
    def test_reads_and_validates_json(self, tmp_path: Path) -> None:
        path = tmp_path / "example.json"
        value = ExampleModel(name="example", value=42)
        path.write_text(value.model_dump_json(), encoding="utf-8")

        result = read_json(path, ExampleModel)

        assert result == Success(value)

    def test_returns_validation_error_for_invalid_json(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "example.json"
        path.write_text(
            '{"name": "example", "value": "invalid"}',
            encoding="utf-8",
        )

        result = read_json(path, ExampleModel)

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), ValidationError)

    def test_returns_io_error_when_file_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "missing.json"

        result = read_json(path, ExampleModel)

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), GyomuIoError)

    def test_round_trip(self, tmp_path: Path) -> None:
        path = tmp_path / "example.json"
        value = ExampleModel(name="example", value=42)

        write_result = write_json(path, value, ExampleModel)
        assert write_result == Success(None)

        read_result = read_json(path, ExampleModel)

        assert read_result == Success(value)


class TestEnumerateFiles:
    def test_enumerate_files(self, tmp_path: Path) -> None:
        (tmp_path / "foo.py").write_text("", encoding="utf-8")
        (tmp_path / "bar.txt").write_text("", encoding="utf-8")
        (tmp_path / "package").mkdir()
        (tmp_path / "package" / "baz.py").write_text("", encoding="utf-8")
        (tmp_path / "package" / "nested").mkdir()
        (tmp_path / "package" / "nested" / "qux.py").write_text(
            "",
            encoding="utf-8",
        )

        result = enumerate_files(tmp_path)

        assert result == frozenset(
            {
                tmp_path / "foo.py",
                tmp_path / "bar.txt",
                tmp_path / "package" / "baz.py",
                tmp_path / "package" / "nested" / "qux.py",
            }
        )

    def test_enumerate_files_with_filter(self, tmp_path: Path) -> None:
        py_file = tmp_path / "foo.py"
        txt_file = tmp_path / "bar.txt"
        py_file.write_text("", encoding="utf-8")
        txt_file.write_text("", encoding="utf-8")

        result = enumerate_files(
            tmp_path,
            filter=lambda path: path.suffix == ".py",
        )

        assert result == frozenset({py_file})

    def test_enumerate_files_returns_relative_paths(self, tmp_path: Path) -> None:
        foo = tmp_path / "foo.py"
        baz = tmp_path / "package" / "baz.py"

        foo.write_text("", encoding="utf-8")
        baz.parent.mkdir()
        baz.write_text("", encoding="utf-8")

        result = enumerate_files(
            tmp_path,
            relative_to=tmp_path,
        )

        assert result == frozenset(
            {
                Path("foo.py"),
                Path("package") / "baz.py",
            }
        )

    def test_enumerate_files_returns_empty_for_empty_directory(
        self,
        tmp_path: Path,
    ) -> None:
        result = enumerate_files(tmp_path)

        assert result == frozenset()


class TestReadYaml:
    def test_reads_and_validates_yaml(self, tmp_path: Path) -> None:
        path = tmp_path / "example.yaml"
        value = ExampleModel(name="example", value=42)
        path.write_text(
            "name: example\nvalue: 42\n",
            encoding="utf-8",
        )

        result = read_yaml(path, ExampleModel)

        assert result == Success(value)

    def test_returns_validation_error_for_invalid_yaml(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "example.yaml"
        path.write_text(
            "name: example\nvalue: invalid\n",
            encoding="utf-8",
        )

        result = read_yaml(path, ExampleModel)

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), ValidationError)

    def test_returns_io_error_when_file_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "missing.yaml"

        result = read_yaml(path, ExampleModel)

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), GyomuIoError)


class TestReadJsonData:
    def test_reads_json_object(self, tmp_path: Path) -> None:
        path = tmp_path / "example.json"
        path.write_text(
            '{"name": "example", "value": 42}',
            encoding="utf-8",
        )

        result = read_json_data(path)

        assert result == Success({"name": "example", "value": 42})

    def test_returns_validation_error_for_invalid_json(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "example.json"
        path.write_text('{"name": "example",', encoding="utf-8")

        result = read_json_data(path)

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, ValidationError)
        assert error.context == "serialization.parse_json"
        assert error.details
        assert "line" in error.details
        assert "column" in error.details

    def test_returns_validation_error_when_root_is_not_object(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "example.json"
        path.write_text('[{"name": "example"}]', encoding="utf-8")

        result = read_json_data(path)

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, ValidationError)

    def test_returns_io_error_when_file_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        path = tmp_path / "missing.json"

        result = read_json_data(path)

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, GyomuIoError)
        assert error.layer == IOLayer.FILESYSTEM
        assert error.operation == IOOperation.READ
        assert error.target == str(path)


class TestCreateTempFile:
    def test_creates_temp_file(self, tmp_path: Path, monkeypatch) -> None:
        monkeypatch.setattr(
            "gyomu_infra.filesystem.file_io.tempfile.tempdir",
            str(tmp_path),
        )

        result = create_temp_file()

        assert isinstance(result, Success)

        path = result.unwrap()
        try:
            assert path.is_file()
            assert path.parent == tmp_path

            # The file is closed and can be opened normally.
            with path.open("w", encoding="utf-8") as file:
                file.write("Hello, Gyomu!")

            assert path.read_text(encoding="utf-8") == "Hello, Gyomu!"
        finally:
            path.unlink(missing_ok=True)

    def test_creates_temp_file_in_specified_directory(
        self,
        tmp_path: Path,
    ) -> None:
        temporary_directory = tmp_path / "validation-workspace"
        temporary_directory.mkdir()

        result = create_temp_file(
            temporary_directory=temporary_directory,
        )

        assert isinstance(result, Success)

        path = result.unwrap()
        try:
            assert path.is_file()
            assert path.parent == temporary_directory
        finally:
            path.unlink(missing_ok=True)

    def test_returns_failure_when_temporary_directory_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        temporary_directory = tmp_path / "nonexistent"

        result = create_temp_file(
            temporary_directory=temporary_directory,
        )

        assert isinstance(result, Failure)

        error = result.failure()
        assert isinstance(error, GyomuIoError)
        assert error.layer == IOLayer.FILESYSTEM
        assert error.operation == IOOperation.WRITE

    def test_returns_failure_when_temp_file_creation_fails(
        self,
        mocker,
    ) -> None:
        mocker.patch(
            "gyomu_infra.filesystem.file_io.tempfile.NamedTemporaryFile",
            side_effect=OSError("Permission denied"),
        )

        result = create_temp_file()

        assert isinstance(result, Failure)

        error = result.failure()
        assert isinstance(error, GyomuIoError)
        assert error.layer == IOLayer.FILESYSTEM
        assert error.operation == IOOperation.WRITE


class TestGetFileStat:
    def test_success(self, tmp_path: Path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text("sample", encoding="utf-8")

        result = get_file_stat(path)

        assert isinstance(result, Success)
        stat_result = result.unwrap()
        assert stat_result is not None
        assert stat_result == path.stat()

    def test_file_not_found(self, tmp_path: Path) -> None:
        path = tmp_path / "not_found.txt"

        result = get_file_stat(path)

        assert isinstance(result, Success)
        assert result.unwrap() is None

    def test_failure_os_error(self, tmp_path: Path, mocker: MockerFixture) -> None:
        path = tmp_path / "sample.txt"
        error = OSError("permission denied")
        mocker.patch.object(Path, "stat", side_effect=error)

        result = get_file_stat(path)

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuIoError)
        assert failure.message == "fail to retrieve file stat"
        assert failure.operation == IOOperation.CHECK
        assert failure.layer == IOLayer.FILESYSTEM
        assert failure.target == str(path)
        assert failure.__cause__ is error


class TestReadSourceText:
    def test_normalize_crlf(self, tmp_path: Path) -> None:
        path = tmp_path / "sample.py"
        path.write_bytes(b"first\r\nsecond\r\n")

        result = read_source_text(FullPath(path))

        assert isinstance(result, Success)
        assert result.unwrap() == "first\nsecond\n"

    def test_normalize_cr(self, tmp_path: Path) -> None:
        path = tmp_path / "sample.py"
        path.write_bytes(b"first\rsecond\r")

        result = read_source_text(FullPath(path))

        assert isinstance(result, Success)
        assert result.unwrap() == "first\nsecond\n"

    def test_failure_read_text(self, tmp_path: Path, mocker: MockerFixture) -> None:
        path = FullPath(tmp_path / "sample.py")
        error = create_gyomu_io_error()
        mocker.patch(
            "gyomu_infra.filesystem.file_io.read_text",
            return_value=Failure(error),
        )

        result = read_source_text(path)

        assert isinstance(result, Failure)
        assert result.failure() is error


class TestDeleteFile:
    def test_success(self, tmp_path: Path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text("sample", encoding="utf-8")

        result = delete_file(path)

        assert isinstance(result, Success)
        assert result.unwrap() is None
        assert not path.exists()

    def test_failure_os_error(self, tmp_path: Path, mocker: MockerFixture) -> None:
        path = tmp_path / "sample.txt"
        error = OSError("permission denied")
        mocker.patch(
            "gyomu_infra.filesystem.file_io.remove",
            side_effect=error,
        )

        result = delete_file(path)

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuIoError)
        assert failure.message == "Failed to delete file."
        assert failure.layer == IOLayer.FILESYSTEM
        assert failure.operation == IOOperation.DELETE
        assert failure.target == str(path)
        assert failure.reason == str(error)


class TestCopyFile:
    def test_success(self, tmp_path: Path) -> None:
        source_file = tmp_path / "source.txt"
        destination_file = tmp_path / "destination.txt"
        source_file.write_text("sample content", encoding="utf-8")

        result = copy_file(source_file, destination_file)

        assert isinstance(result, Success)
        assert result.unwrap() is None
        assert destination_file.read_text(encoding="utf-8") == "sample content"
        assert source_file.exists()

    def test_failure_os_error(self, tmp_path: Path, mocker: MockerFixture) -> None:
        source_file = tmp_path / "source.txt"
        destination_file = tmp_path / "destination.txt"
        error = OSError("permission denied")
        mocker.patch(
            "gyomu_infra.filesystem.file_io.shutil.copy",
            side_effect=error,
        )

        result = copy_file(source_file, destination_file)

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuIoError)
        assert failure.message == "Failed to copy file"
        assert failure.layer == IOLayer.FILESYSTEM
        assert failure.operation == IOOperation.WRITE
        assert failure.target == "copy file"
        assert failure.__cause__ is error


class TestMoveFile:
    def test_success(self, tmp_path: Path) -> None:
        source_file = tmp_path / "source.txt"
        destination_file = tmp_path / "destination.txt"
        source_file.write_text("sample content", encoding="utf-8")

        result = move_file(source_file, destination_file)

        assert isinstance(result, Success)
        assert result.unwrap() is None
        assert not source_file.exists()
        assert destination_file.read_text(encoding="utf-8") == "sample content"

    def test_failure_os_error(self, tmp_path: Path, mocker: MockerFixture) -> None:
        source_file = tmp_path / "source.txt"
        destination_file = tmp_path / "destination.txt"
        error = OSError("permission denied")
        mocker.patch.object(Path, "replace", side_effect=error)

        result = move_file(source_file, destination_file)

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuIoError)
        assert failure.message == "Failed to move file"
        assert failure.layer == IOLayer.FILESYSTEM
        assert failure.operation == IOOperation.WRITE
        assert failure.target == "copy file"
        assert failure.details == {"source_file": source_file}
        assert failure.__cause__ is error
