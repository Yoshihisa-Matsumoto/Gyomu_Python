from typing import Literal, Self

from gyomu_schema.schemas.types import FullPath
from pydantic import BaseModel

VERSION = "1.0"


class NonDocumentableContext(BaseModel):
    """Indicates that a declaration context is non-documentable with a given reason."""

    reason: Literal["generated", "external", "non-documentable-member"]
    """The reason why the element is non-documentable."""

    documentable: Literal[False] = False
    """Flag indicating whether the element is documentable."""


class ContextEntry(BaseModel):
    """Context for generating a docstring for a Python declaration."""

    children: tuple[Self, ...]
    """Child context entries."""
    path: FullPath
