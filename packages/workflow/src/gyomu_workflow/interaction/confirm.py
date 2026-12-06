from pathlib import Path

from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.interaction.request import (
    InteractionRequest,
    InteractionSelectRequest,
    SelectionOption,
)
from gyomu_schema.schemas.interaction.result import InteractionCancelled
from returns.result import Failure, Result, Success


class SimpleConfirmationSelectionProvider:
    """Provides simple confirmation selection options (Yes/No)."""

    def create_selections(
        self, context: None
    ) -> Result[tuple[SelectionOption[bool], ...], GyomuError]:
        """Creates confirmation selection options (Yes/No).

        Args:
            context (None):

        Returns:
            Result[tuple[SelectionOption[bool], ...], GyomuError]: A tuple of boolean
                selection options (Yes/No) or a GyomuError.
        """
        selections: list[SelectionOption[bool]] = []

        selections.append(SelectionOption[bool](label="Yes", value=True))
        selections.append(SelectionOption[bool](label="No", value=False))
        return Success(tuple(selections))


def _build_simple_confirm_selection_request(
    instructuion: str, initial_value: bool | None
) -> InteractionRequest[
    str,
    Path,
    None,
    bool,
]:
    """Builds a selection request for simple confirmation.

    Args:
        instructuion (str): The instruction text for the confirmation.
        initial_value (bool | None): Optional initial boolean value.

    Returns:
        InteractionRequest[str, Path, None, bool]: An InteractionRequest configured for
            simple confirmation.
    """
    return InteractionSelectRequest[None, bool](
        instruction=instructuion,
        context=None,
        selection_provider=SimpleConfirmationSelectionProvider(),
        initial_value=initial_value,
    )


def simple_confirm(
    instruction: str,
    interaction: InteractionExecutor[str, Path],
    initial_value: bool | None,
) -> Result[bool | None, GyomuError]:
    """Executes a simple confirmation interaction.

    Args:
        instruction (str): The instruction text for the confirmation.
        interaction (InteractionExecutor[str, Path]): The interaction executor to run
            the request.
        initial_value (bool | None): Optional initial boolean value.

    Returns:
        Result[bool | None, GyomuError]: Result containing the confirmed boolean value,
            None if cancelled, or a GyomuError.
    """
    request = _build_simple_confirm_selection_request(
        instructuion=instruction, initial_value=initial_value
    )
    interaction_result = interaction.execute(request=request)
    if isinstance(interaction_result, Failure):
        return interaction_result
    reaction = interaction_result.unwrap()
    if isinstance(reaction, InteractionCancelled):
        return Success(None)

    return Success(reaction.value)
