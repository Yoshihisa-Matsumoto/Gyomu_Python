from dataclasses import dataclass


@dataclass(frozen=True)
class InteractionAccepted[ValueT]:
    """Represents an accepted interaction result containing a value."""

    value: ValueT
    """The accepted interaction value."""


@dataclass(frozen=True)
class InteractionCancelled:
    """Represents a cancelled interaction result."""

    pass


type InteractionResult[ValueT] = InteractionAccepted[ValueT] | InteractionCancelled
"""Represents the outcome of an interaction, which can be either accepted or
cancelled.
"""
