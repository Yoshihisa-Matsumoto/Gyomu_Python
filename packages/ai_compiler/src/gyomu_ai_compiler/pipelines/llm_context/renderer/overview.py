from gyomu_schema.conversation.conversation import ConversationSchema
from gyomu_schema.conversation.message import MessageSchema
from gyomu_schema.error.io import GyomuIoError
from gyomu_schema.schemas.concept.llm_context.input import LlmContextBuildContext
from gyomu_schema.utility.serialization import dump_json
from pydantic import BaseModel
from returns.result import Failure, Result, Success

from gyomu_ai_compiler.prompts.load import load_prompt


class LlmContextOverviewUserData(BaseModel):
    """Represents user data containing a mission and concept summary for overview
    generation.

    Represents user data containing the mission and concept summary for overview
    generation.
    """

    mission: str
    """The mission statement for the package."""

    concept_summary: str
    """A summary of the concept."""


def build_overview_messages(
    context: LlmContextBuildContext,
) -> Result[ConversationSchema, GyomuIoError]:
    """Build overview messages for LLM context generation.

    Builds the overview conversation messages from the provided LLM context build
    context.

    Args:
        context (LlmContextBuildContext): The LLM context build context containing
            project knowledge and concept summary.

    Returns:
        Result[ConversationSchema, GyomuIoError]: A Result containing the
            ConversationSchema upon success or GyomuIOError upon failure.
    """
    prompt_result = load_prompt(name="llm_context/overview-generate.md")
    if isinstance(prompt_result, Failure):
        return prompt_result
    user_data = LlmContextOverviewUserData(
        mission=context.knowledge.package.mission,
        concept_summary=context.concept.summary,
    )
    conversation = ConversationSchema(
        system=MessageSchema.system_text(prompt_result.unwrap())
    ).with_request(
        MessageSchema.user_text(
            dump_json(user_data, indent=2, model_type=LlmContextOverviewUserData)
        )
    )
    return Success(conversation)
