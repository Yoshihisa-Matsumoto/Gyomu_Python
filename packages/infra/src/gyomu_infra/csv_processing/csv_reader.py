import codecs
import csv as csvmodule
from collections.abc import Iterator
from io import TextIOBase
from typing import BinaryIO, TextIO, cast

from gyomu_schema.convert import convert
from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.validation import ValidationError
from pydantic import BaseModel
from returns.result import Failure, Result, Success

from gyomu_infra.csv_processing.csv_options import (
    CsvHeaderMode,
    CsvIoOptions,
    CsvNoHeaderMode,
    CsvParseOptions,
    CsvReadOptions,
)
from gyomu_infra.stream.record_stream import RecordStream


class CsvReader[T: BaseModel]:
    """Reads and parses CSV data into validated Pydantic models."""

    def __init__(
        self,
        stream: BinaryIO | TextIO,
        *,
        schema: type[T],
        options: CsvReadOptions[T] | None = None,
    ) -> None:
        self.stream = stream
        self.schema = schema
        self.options = options

    def records(self) -> RecordStream[T, GyomuIoError | ValidationError]:
        """Returns a stream of parsed and validated records."""

        raw = RecordStream(
            _parse_raw_records(
                self.stream,
                self.options,
            )
        )

        result = raw.map_result(lambda row: convert(self.schema, row))

        if self.options is not None and self.options.filter is not None:
            result = result.filter(self.options.filter)

        return result


class CsvRawReader:
    """Reads and parses CSV data into raw string dictionaries without validation."""

    def __init__(
        self,
        stream: BinaryIO | TextIO,
        *,
        options: CsvReadOptions[dict[str, str]] | None = None,
    ) -> None:
        self.stream = stream
        self.options = options

    def records(
        self,
    ) -> RecordStream[dict[str, str], GyomuIoError]:
        """Returns a stream of raw string dictionaries parsed from the CSV."""

        return RecordStream(_parse_raw_records(self.stream, self.options))


def _parse_raw_records(
    stream: BinaryIO | TextIO,
    options: CsvIoOptions | None,
) -> Iterator[Result[dict[str, str], GyomuIoError]]:
    """Parses raw records from a CSV stream."""

    options = options or CsvIoOptions()

    try:
        for row in _parse_csv(
            _text_stream(
                stream,
                options.encoding,
                options.utf8_bom,
            ),
            options,
        ):
            if options.filter_raw is not None and not options.filter_raw(row):
                continue

            yield Success(row)

    except csvmodule.Error as exc:
        yield Failure(
            GyomuIoError(
                message="Failed to parse CSV",
                layer=IOLayer.STREAM,
                operation=IOOperation.READ,
                context="gyomu_infra.csv.csv_reader._parse_raw_record",
            ).chain(exc)
        )


def _text_stream(stream: TextIO | BinaryIO, encoding: str, utf8_bom: bool) -> TextIO:
    """Wraps a stream into a text stream with the specified encoding."""

    if isinstance(stream, (TextIOBase, TextIO)):
        return stream

    target_encoding = "utf-8-sig" if utf8_bom else encoding
    return cast(TextIO, codecs.getreader(target_encoding)(stream))


def _parse_csv(
    stream: TextIO,
    options: CsvParseOptions,
) -> Iterator[dict[str, str]]:
    """Parses a text stream using the standard csv module and options."""

    reader = csvmodule.reader(
        stream,
        delimiter=options.delimiter,
        quotechar=options.quotechar,
        doublequote=options.doublequote,
        escapechar=options.escapechar,
        skipinitialspace=options.skipinitialspace,
        strict=options.strict,
    )

    if isinstance(options.columns, CsvHeaderMode):
        header = next(reader)

        header_index = {name: index for index, name in enumerate(header)}

        for row in reader:
            yield _map_header_row(row, header_index, options.columns)
    else:
        for row in reader:
            yield _map_index_row(row, options.columns)


def _map_header_row(
    row: list[str],
    header_index: dict[str, int],
    columns: CsvHeaderMode,
) -> dict[str, str]:
    """Maps a CSV row using header names based on configuration."""

    if columns.fields is None:
        return {
            header: row[index]
            for header, index in header_index.items()
            if index < len(row)
        }

    return {
        field.name: row[header_index[field.header]]
        for field in columns.fields
        if field.header in header_index and header_index[field.header] < len(row)
    }


def _map_index_row(
    row: list[str],
    columns: CsvNoHeaderMode,
) -> dict[str, str]:
    """Maps a CSV row using column indices based on configuration."""

    if columns.fields is None:
        return {f"COLUMN{index}": value for index, value in enumerate(row)}

    return {
        field.name: row[field.index]
        for field in columns.fields
        if field.index < len(row)
    }
