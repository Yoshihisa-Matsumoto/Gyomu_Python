from collections.abc import Callable, Mapping
from subprocess import Popen
from unittest.mock import Mock

from gyomu_infra.archive.zip import ZipEntry
from gyomu_infra.csv_processing.csv_options import (
    CsvColumnMode,
    CsvEncodingOptions,
    CsvHeaderField,
    CsvHeaderMode,
    CsvIndexField,
    CsvIoOptions,
    CsvNoHeaderMode,
    CsvParseOptions,
    CsvWriteOptions,
)
from gyomu_infra.process.error import ProcessError
from gyomu_infra.process.model import ProcessHandle, ProcessResult


def create_process_error(
    message: str = "test",
    command: tuple[str, ...] = (),
    exit_code: int | None = None,
    details: Mapping[str, object] | None = None,
) -> ProcessError:
    return ProcessError(
        message=message, command=command, exit_code=exit_code, details=details
    )


def create_zip_entry(
    index: int = 1,
    path: str = "test",
    crc32: int = 1,
    uncompressed_size: int = 1,
    is_directory: bool = False,
) -> ZipEntry:
    return ZipEntry(
        index=index,
        path=path,
        crc32=crc32,
        uncompressed_size=uncompressed_size,
        is_directory=is_directory,
    )


def create_csv_header_field(
    header: str = "test",
    name: str = "test",
) -> CsvHeaderField:
    return CsvHeaderField(
        header=header,
        name=name,
    )


def create_csv_index_field(
    index: int = 1,
    name: str = "test",
) -> CsvIndexField:
    return CsvIndexField(
        index=index,
        name=name,
    )


def create_csv_header_mode(
    fields: tuple[CsvHeaderField, ...] | None = (),
) -> CsvHeaderMode:
    return CsvHeaderMode(
        fields=fields,
    )


def create_csv_no_header_mode(
    fields: tuple[CsvIndexField, ...] | None = (),
) -> CsvNoHeaderMode:
    return CsvNoHeaderMode(
        fields=fields,
    )


def create_csv_parse_options(
    delimiter: str = "test",
    quotechar: str = "test",
    doublequote: bool = False,
    escapechar: str | None = "test",
    skipinitialspace: bool = False,
    strict: bool = False,
    columns: CsvColumnMode = create_csv_no_header_mode(),  # noqa: B008
) -> CsvParseOptions:
    return CsvParseOptions(
        delimiter=delimiter,
        quotechar=quotechar,
        doublequote=doublequote,
        escapechar=escapechar,
        skipinitialspace=skipinitialspace,
        strict=strict,
        columns=columns,
    )


def create_csv_encoding_options(
    utf8_bom: bool = False,
    encoding: str = "test",
) -> CsvEncodingOptions:
    return CsvEncodingOptions(
        utf8_bom=utf8_bom,
        encoding=encoding,
    )


def create_csv_io_options(
    delimiter: str = "test",
    quotechar: str = "test",
    doublequote: bool = False,
    escapechar: str | None = None,
    skipinitialspace: bool = False,
    strict: bool = False,
    columns: CsvColumnMode = create_csv_no_header_mode(),
    utf8_bom: bool = False,
    encoding: str = "test",
    filter_raw: Callable[[dict[str, str]], bool] | None = None,
) -> CsvIoOptions:
    return CsvIoOptions(
        delimiter=delimiter,
        quotechar=quotechar,
        doublequote=doublequote,
        escapechar=escapechar,
        skipinitialspace=skipinitialspace,
        strict=strict,
        columns=columns,
        utf8_bom=utf8_bom,
        encoding=encoding,
        filter_raw=filter_raw,
    )


def create_csv_write_options(
    delimiter: str = "test",
    quotechar: str = "test",
    doublequote: bool = False,
    escapechar: str | None = None,
    columns: dict[str, str] | None = None,
    utf8_bom: bool = False,
    encoding: str = "test",
    lineterminator: str = "test",
) -> CsvWriteOptions:
    return CsvWriteOptions(
        delimiter=delimiter,
        quotechar=quotechar,
        doublequote=doublequote,
        escapechar=escapechar,
        columns=columns,
        utf8_bom=utf8_bom,
        encoding=encoding,
        lineterminator=lineterminator,
    )


def create_process_result(
    exit_code: int = 1,
    stdout: str = "test",
    stderr: str = "test",
) -> ProcessResult:
    return ProcessResult(
        exit_code=exit_code,
        stdout=stdout,
        stderr=stderr,
    )


def create_process_handle(
    process: Popen[str] = Mock(spec=Popen),
) -> ProcessHandle:
    return ProcessHandle(
        process=process,
    )
