from dataclasses import dataclass
from enum import Enum

from pydantic import BaseModel

from gyomu_schema.schemas.config.test.model_defaults import Parameter
from gyomu_schema.schemas.python.location import SourceLocation
from gyomu_schema.schemas.python.type.type_analysis import TypeAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
)


@dataclass(frozen=True)
class ParameterInfo:
    name: str
    """The name of the parameter."""

    parameter_type: TypeAnalysis
    """The type analysis of the parameter."""

    default: Parameter | None
    """The default value of the parameter, if any."""


class TargetClassKind(Enum):
    DATACLASS = "dataclass"
    """Dataclass target kind."""

    PYDANTIC_MODEL = "pydantic_model"
    """Pydantic model target kind."""

    GYOMU_ERROR = "gyomu_error"
    """Gyomu error target kind."""


@dataclass(frozen=True)
class HelperInventoryItem:
    target_identity: DeclarationIdentity
    """The target identity associated with the helper item."""

    function_name: str
    """The name of the helper function."""

    parameters: tuple[ParameterInfo, ...]
    """The parameters accepted by the helper function."""


# @dataclass(frozen=True)
# class ExpectedHelperInventoryItem(HelperInventoryItem):
#     kind: TargetClassKind


@dataclass(frozen=True)
class ExistingHelperInventoryItem(HelperInventoryItem):
    location: SourceLocation
    """The source location of the existing helper item."""


@dataclass(frozen=True)
class HelperUpdate:
    file_path: ProjectRelativePath
    """The project-relative file path of the helper update."""

    expected: HelperInventoryItem
    """The expected helper inventory item."""

    existing: HelperInventoryItem
    """The existing helper inventory item."""


@dataclass(frozen=True)
class HelperFileInventory:
    file_path: ProjectRelativePath
    """The project-relative file path."""

    items: tuple[ExistingHelperInventoryItem, ...]
    """The existing helper inventory items in the file."""

    source_lines: tuple[str, ...]
    """The lines of source code in the file."""


@dataclass(frozen=True)
class HelperReconcileResult:
    create: tuple[HelperInventoryItem, ...]
    """Items to be created."""

    update: tuple[HelperUpdate, ...]
    """Updates to be applied."""

    unchanged: tuple[ExistingHelperInventoryItem, ...]
    """Items left unchanged."""

    delete_candidates: tuple[ExistingHelperInventoryItem, ...]
    """Candidates for deletion."""


class HelperFileAllocation(BaseModel):
    path: PythonPath
    """The Python path associated with the allocation."""

    helper_filename: str
    """The filename of the helper."""


class HelperConfig(BaseModel):
    helper_directory: str = "test_support"
    """The directory where test helpers are stored."""

    file_allocation: tuple[HelperFileAllocation, ...] = ()
    """Tuple of helper file allocations."""
