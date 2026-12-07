from collections.abc import Mapping
from dataclasses import dataclass

from gyomu_schema.error.base import BaseError
from gyomu_schema.schemas.python.types import DeclarationIdentity
from gyomu_schema.schemas.testing.helper import ParameterInfo


@dataclass(frozen=True)
class MissingFunctionParameterDefault:
    """Represents a missing function parameter default value.

    Represents a missing function parameter default value error.
    """

    identity: DeclarationIdentity
    """The declaration identity.

    The declaration identity associated with the missing default.
    """
    parameter: ParameterInfo
    """The parameter information.

    Information about the parameter lacking a default value.
    """


@dataclass(frozen=True)
class MissingTypeParameterDefaultError:
    """Represents a missing type parameter default value error.

    Represents an error due to a missing type parameter default value.
    """

    symbol_name: str
    """The symbol name.

    The name of the symbol with the missing default.
    """


class ParameterDefaultResolutionError(BaseError):
    """Error raised when parameter defaults fail to resolve.

    Raised when parameter default values cannot be resolved.
    """

    target_identity: DeclarationIdentity
    function_parameters: tuple[MissingFunctionParameterDefault, ...]
    type_parameters: tuple[MissingTypeParameterDefaultError, ...]

    def __init__(
        self,
        message: str,
        *,
        target_identity: DeclarationIdentity,
        function_parameters: tuple[MissingFunctionParameterDefault, ...],
        type_parameters: tuple[MissingTypeParameterDefaultError, ...],
        context: str | None = None,
        details: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(
            message,
            context=context,
            details=details,
        )
        self.target_identity = target_identity
        self.function_parameters = function_parameters
        self.type_parameters = type_parameters
