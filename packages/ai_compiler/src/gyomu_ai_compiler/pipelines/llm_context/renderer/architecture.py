from gyomu_facts.package.analysis import PackageFacts, TopScoreDirectorySelection
from gyomu_schema.conversation.conversation import ConversationSchema
from gyomu_schema.conversation.message import MessageSchema
from gyomu_schema.error.io import GyomuIoError
from gyomu_schema.schemas.concept.llm_context.input import LlmContextBuildContext
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.utility.serialization import dump_json
from pydantic import BaseModel
from returns.result import Failure, Result, Success

from gyomu_ai_compiler.prompts.load import load_prompt


class LlmContextArchitectureDirectorySummary(BaseModel):
    """Defines a summary of directory structure containing path, summary,
    responsibilities, and relationships.
    """

    path: ProjectRelativePath
    """Project-relative path of the directory."""

    summary: str
    """Summary of the directory's purpose and concept."""

    responsibilities: list[str]
    """List of responsibilities associated with the directory."""

    relationships: list[str]
    """List of relationships associated with the directory."""


class LlmContextArchitectureUserData(BaseModel):
    """Defines user data containing a list of directory summaries."""

    directories: list[LlmContextArchitectureDirectorySummary]
    """List of directory summaries."""


def build_architecture_messages(
    context: LlmContextBuildContext,
) -> Result[ConversationSchema, GyomuIoError]:
    """Builds architecture conversation messages from document context.

    Args:
            context (LlmContextBuildContext): Document base context containing project
                analysis
    and concept information.

        Returns:
            Result[ConversationSchema, GyomuIOError]: A result containing the
    conversation
                schema or an IO error.
    """
    prompt_result = load_prompt(name="llm_context/architecture-generate.md")
    if isinstance(prompt_result, Failure):
        return prompt_result

    target_directories = PackageFacts(context.analysis).get_ranked_directories(
        TopScoreDirectorySelection(limit=5)
    )

    user_data = LlmContextArchitectureUserData(
        directories=[
            LlmContextArchitectureDirectorySummary(
                path=directory.path,
                summary=directory.concept.summary,
                responsibilities=directory.concept.responsibilities,
                relationships=directory.concept.relationships,
            )
            for directory in target_directories
        ],
    )
    conversation = ConversationSchema(
        system=MessageSchema.system_text(prompt_result.unwrap())
    ).with_request(
        MessageSchema.user_text(
            dump_json(user_data, indent=2, model_type=LlmContextArchitectureUserData)
        )
    )
    return Success(conversation)
