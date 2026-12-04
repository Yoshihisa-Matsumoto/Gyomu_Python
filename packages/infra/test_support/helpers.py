from collections.abc import Mapping

from gyomu_infra.archive.zip import ZipEntry
from gyomu_infra.csv.csv_options import (
    CsvColumnMode,
    CsvEncodingOptions,
    CsvHeaderField,
    CsvHeaderMode,
    CsvIndexField,
    CsvNoHeaderMode,
    CsvParseOptions,
)
from gyomu_infra.process.error import ProcessError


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
