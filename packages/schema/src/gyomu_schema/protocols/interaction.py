from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from returns.result import Result

from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.error.validation import ValidationError

if TYPE_CHECKING:
    from gyomu_schema.schemas.interaction.request import (
        InteractionRequest,
        SelectionOption,
    )
    from gyomu_schema.schemas.interaction.result import InteractionResult


class ValueCodec[RawInputT, ContextT, ValueT](Protocol):
    """Protocol for decoding raw input into a typed value.

    Parses raw input into a value using a context.
    """

    def parse(
        self,
        raw_input: RawInputT,
        context: ContextT,
    ) -> Result[ValueT, ValidationError]: ...


class DocumentCodec[DocumentT, ContextT, ValueT](Protocol):
    """Protocol for decoding a document into a typed value.

    Parses a document into a value using a context.
    """

    def parse(
        self,
        document: DocumentT,
        context: ContextT,
    ) -> Result[ValueT, ValidationError]: ...


class DocumentTextProvider[ContextT](Protocol):
    """Protocol for providing initial document text.

    Creates the initial text for a document using a context.
    """

    def create_initial_text(
        self,
        context: ContextT,
    ) -> Result[str, GyomuError]: ...


class SelectionProvider[ContextT, ValueT](Protocol):
    """Protocol for providing selection options.

    Creates selection options using a context.
    """

    def create_selections(
        self, context: ContextT
    ) -> Result[tuple[SelectionOption[ValueT], ...], GyomuError]: ...


class InteractionExecutor[DirectRawInputT, DocumentT](Protocol):
    """Protocol for executing interactions.

    Executes an interaction request and returns the result.
    """

    def execute[ContextT, ValueT](
        self,
        request: InteractionRequest[
            DirectRawInputT,
            DocumentT,
            ContextT,
            ValueT,
        ],
    ) -> Result[InteractionResult[ValueT], GyomuError]: ...
