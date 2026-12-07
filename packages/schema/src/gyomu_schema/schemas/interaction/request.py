from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Literal

from gyomu_schema.protocols.interaction import (
    DocumentCodec,
    DocumentTextProvider,
    SelectionProvider,
    ValueCodec,
)


class InputMode(StrEnum):
    """Defines input modes for interaction requests (direct, document, or select)."""

    DIRECT = "direct"
    """Direct input mode.

    Direct input mode.
    """
    DOCUMENT = "document"
    """Document input mode.

    Document input mode.
    """
    SELECT = "select"
    """Select input mode.

    Select input mode.
    """


@dataclass(frozen=True)
class InteractionBaseRequest[ContextT]:
    """Base dataclass for interaction requests containing instruction and context."""

    instruction: str
    """Instruction for the interaction.

    Instruction for the interaction.
    """
    context: ContextT
    """Context data for the interaction.

    Context data for the interaction.
    """


@dataclass(frozen=True)
class InteractionDirectRequest[RawInputT, ContextT, ValueT](
    InteractionBaseRequest[ContextT]
):
    """Represents a direct input interaction request with a value codec and optional
    initial value.
    """

    codec: ValueCodec[RawInputT, ContextT, ValueT]
    """Codec for processing raw input.

    Codec for processing raw input.
    """

    input_mode: Literal[InputMode.DIRECT] = InputMode.DIRECT
    """Input mode identifier.

    Input mode identifier.
    """
    initial_value: ValueT | None = None
    """Initial value for the request.

    Initial value for the request.
    """


@dataclass(frozen=True)
class InteractionDocumentRequest[DocumentT, ContextT, ValueT](
    InteractionBaseRequest[ContextT]
):
    """Represents a document-based interaction request with a codec, text provider,
    and optional file settings.
    """

    codec: DocumentCodec[DocumentT, ContextT, ValueT]
    """Codec for processing documents.

    Codec for processing documents.
    """
    text_provider: DocumentTextProvider[ContextT]
    """Provider for document text content.

    Provider for document text content.
    """
    input_mode: Literal[InputMode.DOCUMENT] = InputMode.DOCUMENT
    """Input mode identifier.

    Input mode identifier.
    """
    initial_value: ValueT | None = None
    """Initial value for the request.

    Initial value for the request.
    """
    temporary_directory: Path | None = None
    """Temporary directory for documents.

    Temporary directory for document handling.
    """
    temporary_file_extension: str | None = None
    """Temporary file extension.

    File extension for temporary documents.
    """


@dataclass(frozen=True)
class SelectionOption[ValueT]:
    """Defines a selection option with a label and corresponding value."""

    label: str
    """Display label for the option.

    Display label for the option.
    """
    value: ValueT
    """Associated option value.

    Value associated with the option.
    """


@dataclass(frozen=True)
class InteractionSelectRequest[ContextT, ValueT](InteractionBaseRequest[ContextT]):
    """Represents a selection-based interaction request with a selection provider and
    optional initial value.
    """

    selection_provider: SelectionProvider[ContextT, ValueT]
    """Provider for selection options.

    Provider for available selection options.
    """
    input_mode: Literal[InputMode.SELECT] = InputMode.SELECT
    """Input mode identifier.

    Input mode identifier.
    """
    initial_value: ValueT | None = None
    """Initial value for the request.

    Initial value for the request.
    """


type InteractionRequest[DirectRawInputT, DocumentT, ContextT, ValueT] = (
    InteractionDirectRequest[DirectRawInputT, ContextT, ValueT]
    | InteractionDocumentRequest[DocumentT, ContextT, ValueT]
    | InteractionSelectRequest[ContextT, ValueT]
)
"""Type alias representing any of the interaction request types (direct, document, or
select).
"""
