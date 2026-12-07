import json
import shutil
import tempfile
from collections.abc import Callable
from os import remove, stat_result
from pathlib import Path
from typing import Any

from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.schemas.types import FullPath
from gyomu_schema.utility.serialization import dump_json, validate_json, validate_yaml
from returns.result import Failure, Result, Success


def get_file_stat(path: Path) -> Result[stat_result | None, GyomuIoError]:
    """Retrieve the file status or return None if not found."""

    try:
        stat_result = path.stat()
    except FileNotFoundError:
        return Success(None)
    except OSError as error:
        return Failure(
            GyomuIoError(
                message="fail to retrieve file stat",
                operation=IOOperation.CHECK,
                layer=IOLayer.FILESYSTEM,
                target=str(path),
            ).chain(error)
        )

    return Success(stat_result)


def ensure_directory(path: Path) -> Result[None, GyomuIoError]:
    """Ensure that a directory exists at the given path, creating it and parent
    directories as needed.
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
        return Success(None)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to ensure directory.",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.WRITE,
                target=str(path),
                reason=str(error),
            )
        )


def read_text(
    path: Path,
) -> Result[str, GyomuIoError]:
    """Read text content from a file with UTF-8 encoding."""

    try:
        with path.open("r", newline="", encoding="utf-8") as file:
            source = file.read()
            return Success(source)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to read file.",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.READ,
                target=str(path),
                reason=str(error),
            )
        )


def read_source_text(
    path: FullPath,
) -> Result[str, GyomuIoError]:
    """Gyomu Context:
            Normalize line endings to LF (
    ) when reading Python source files.

    Gyomu uses line, column, and offset information
            when analyzing and updating source code.
            If source files use different line ending styles,
            such as CRLF (
    ) and LF (
    ), the calculated offsets
            may no longer match the actual positions in the source text.
            Therefore, Python source files are normalized to LF when they are read,
            and all subsequent analysis and source update operations assume LF line
    endings.

            This behavior is specific to Python source files and
            should not be applied to arbitrary text files.
            Therefore, read_source_text() is provided separately
            from the generic read_text() function.
    """
    return read_text(path).map(
        lambda source: source.replace("\r\n", "\n").replace("\r", "\n")
    )


def write_text(
    path: Path,
    content: str,
    *,
    create_parent: bool = True,
) -> Result[None, GyomuIoError]:
    """Write text content to a file with UTF-8 encoding."""

    if create_parent:
        directory_result = ensure_directory(path.parent)

        if isinstance(directory_result, Failure):
            return directory_result

    try:
        with path.open("w", encoding="utf-8", newline="\n") as file:
            file.write(content)

        return Success(None)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to write file.",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.WRITE,
                target=str(path),
                reason=str(error),
            )
        )


def read_json[T](
    path: Path,
    model_type: type[T],
) -> Result[T, GyomuIoError | ValidationError]:
    """Read and validate a JSON file into a specified model type."""

    text_result = read_text(path)

    if isinstance(text_result, Failure):
        return text_result

    return validate_json(model_type, text_result.unwrap())


def read_json_data(
    path: Path,
) -> Result[dict[str, Any], GyomuIoError | ValidationError]:
    """Read and parse JSON data from a file into a dictionary."""

    text_result = read_text(path)

    if isinstance(text_result, Failure):
        return text_result

    try:
        data = json.loads(text_result.unwrap())
    except json.JSONDecodeError as error:
        return Failure(
            ValidationError(
                "Failed to parse JSON.",
                details={
                    "message": error.msg,
                    "line": error.lineno,
                    "column": error.colno,
                },
                context="serialization.parse_json",
            ).chain(error)
        )

    if not isinstance(data, dict):
        return Failure(
            ValidationError(
                "Expected a JSON object at the root.",
            )
        )

    return Success(data)


def read_yaml[T](
    path: Path,
    model_type: type[T],
) -> Result[T, GyomuIoError | ValidationError]:
    """Read and validate a YAML file into a specified model type."""

    text_result = read_text(path)

    if isinstance(text_result, Failure):
        return text_result

    return validate_yaml(model_type, text_result.unwrap())


def write_json[T](
    path: Path, value: T, value_type: type[T], indent: int | None = 2
) -> Result[None, GyomuIoError]:
    """Serialize a value to JSON and write it to a file."""

    content = dump_json(value, value_type, indent=indent)
    return write_text(path, content)


def enumerate_files(
    path: Path,
    filter: Callable[[Path], bool] | None = None,
    relative_to: Path | None = None,
) -> frozenset[Path]:
    """Enumerate all files recursively within a given directory, optionally applying
    a filter.
    """
    files = (file for file in path.rglob("*") if file.is_file())

    if filter is not None:
        files = (file for file in files if filter(file))

    if relative_to:
        return frozenset(file.relative_to(relative_to) for file in files)

    return frozenset(files)


def delete_file(path: Path) -> Result[None, GyomuIoError]:
    """Delete a file at the specified path."""

    try:
        remove(path)
        return Success(None)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to delete file.",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.DELETE,
                target=str(path),
                reason=str(error),
            )
        )


def create_temp_file(
    temporary_directory: Path | None = None, extension: str | None = None
) -> Result[Path, GyomuIoError]:
    """Create an empty temporary file and return its path.

    Gyomu Context:
        The file is closed before the path is returned and is not deleted
        automatically.
    """
    suffix: str | None = None
    if extension is not None:
        suffix = "." + extension if "." not in extension else extension
    try:
        with tempfile.NamedTemporaryFile(
            delete=False, dir=temporary_directory, suffix=suffix
        ) as file:
            path = Path(file.name)

        return Success(path)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to create temporary file.",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.WRITE,
                target="temporary file",
                reason=str(error),
            ).chain(error)
        )


def copy_file(source_file: Path, destination_file: Path) -> Result[None, GyomuIoError]:
    """Copy a file from the source path to the destination path."""

    try:
        shutil.copy(src=source_file, dst=destination_file)
        return Success(None)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to copy file",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.WRITE,
                target="copy file",
            ).chain(error)
        )


def move_file(source_file: Path, destination_file: Path) -> Result[None, GyomuIoError]:
    """Move or rename a file from the source path to the destination path."""

    try:
        source_file.replace(destination_file)
        return Success(None)
    except OSError as error:
        return Failure(
            GyomuIoError(
                "Failed to move file",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.WRITE,
                target="copy file",
                details={"source_file": source_file},
            ).chain(error)
        )
