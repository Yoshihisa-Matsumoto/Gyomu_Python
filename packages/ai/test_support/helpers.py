from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

from gyomu_ai.error.route import RoutingError
from gyomu_ai.execution.context import AiExecutionContext, AiModelContext
from gyomu_ai.execution.parameter import (
    GenerateTextParams,
    StreamTextParams,
    ToolConfig,
    ToolLoopPolicy,
    ToolLoopPolicyMaxSteps,
    ToolLoopPolicyUntilFinished,
    ToolLoopPolicyUntilToolCalled,
)
from gyomu_ai.execution.result import (
    AiAssistantTextMessage,
    AiEmbeddingResult,
    AiFinishReason,
    AiGenerateTextResult,
    AiGenerationMetadata,
    AiMessagePart,
    AiTextDeltaResultPart,
    AiToolCallGroup,
    AiToolCallResultPart,
    AiToolUsage,
    AiUsage,
)
from gyomu_ai.model.ai_model import AiModelKey, BucketId
from gyomu_ai.provider.pydantic_ai.ai_model import (
    PydanticAiEmbedderDefinition,
    PydanticAiModelDefinition,
    PydanticAiModelRegistry,
)
from gyomu_ai.provider.pydantic_ai.build_prompt import PydanticAiMessages
from gyomu_ai.provider.pydantic_ai.google import (
    GoogleApiConfig,
    create_default_pydantic_ai_model_registry,
)
from gyomu_ai.provider.pydantic_ai.route_registry import AiConfiguration, initialize_ai
from gyomu_ai.provider.pydantic_ai.routing import (
    ModelRoute,
    ModelRouteId,
    ModelRoutes,
    ModelRouteTableId,
    RouteNode,
)
from gyomu_ai.tool.ai_tool import AiTool, PublicError, ToolFailureResult
from gyomu_schema.conversation.conversation import ConversationSchema
from gyomu_schema.option.retry import RetryObserver, RetryOption
from pydantic_ai import Embedder, ModelMessage, UserContent
from pydantic_ai.agent.abstract import AgentInstructions
from pydantic_ai.models import Model

from packages.schema.test_support.helpers import (
    create_conversation_schema,
    create_retry_option,
)


def register_test_google_routing(
    project_dot_env: Path,
    route_id_list: list[ModelRouteId],
    retry_observer: RetryObserver | None = None,
) -> None:
    route: RouteNode = RouteNode(
        registry=create_default_pydantic_ai_model_registry(project_dot_env)
    )
    routes: dict[ModelRouteId, ModelRoute] = {}
    for route_id in route_id_list:
        routes[route_id] = ModelRoute((route,))
    initialize_ai(
        AiConfiguration(
            model_routes=ModelRoutes(routes=routes), retry_observer=retry_observer
        )
    )


def build_pydantic_ai_model_definition(
    create_model: Callable[[AiModelContext | None], Model] = lambda _: MagicMock(
        spec=Model
    ),
    bucket_id: BucketId = BucketId("test-model"),
) -> PydanticAiModelDefinition:
    return PydanticAiModelDefinition(
        create_model=create_model,
        bucket_id=bucket_id,
    )


def build_pydantic_ai_embedder_definition(
    create_embedder: Callable[[AiModelContext | None], Embedder] = lambda _: MagicMock(
        spec=Embedder
    ),
    bucket_id: BucketId = BucketId("test-embedding"),
) -> PydanticAiEmbedderDefinition:
    return PydanticAiEmbedderDefinition(
        create_embedder=create_embedder,
        bucket_id=bucket_id,
    )


def create_pydantic_ai_model_registry(
    fast: PydanticAiModelDefinition = build_pydantic_ai_model_definition(),
    smart: PydanticAiModelDefinition = build_pydantic_ai_model_definition(),
    reasoning: PydanticAiModelDefinition = build_pydantic_ai_model_definition(),
    vision: PydanticAiModelDefinition = build_pydantic_ai_model_definition(),
    embedding: PydanticAiEmbedderDefinition = build_pydantic_ai_embedder_definition(),
) -> PydanticAiModelRegistry:
    return PydanticAiModelRegistry(
        fast=fast,
        smart=smart,
        reasoning=reasoning,
        vision=vision,
        embedding=embedding,
    )


def create_ai_tool_usage(
    input_tokens: int = 1,
    output_tokens: int = 1,
    total_tokens: int = 1,
) -> AiToolUsage:
    return AiToolUsage(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
    )


def create_ai_tool_call_result_part(
    tool_name: str = "test",
    tool_call_id: str = "test",
    input: Any = "test",
    output: Any | None = None,
    elapsed_second: float | None = None,
) -> AiToolCallResultPart:
    return AiToolCallResultPart(
        tool_name=tool_name,
        tool_call_id=tool_call_id,
        input=input,
        output=output,
        elapsed_second=elapsed_second,
    )


def create_ai_tool_call_group(
    calls: list[AiToolCallResultPart] = [create_ai_tool_call_result_part()],
    usage: AiToolUsage = create_ai_tool_usage(),
) -> AiToolCallGroup:
    return AiToolCallGroup(
        calls=calls,
        usage=usage,
    )


def create_ai_text_delta_result_part(
    text: str = "test",
) -> AiTextDeltaResultPart:
    return AiTextDeltaResultPart(
        text=text,
    )


def create_ai_assistant_text_message(
    parts: tuple[AiMessagePart, ...] = (),
    text: str = "test",
) -> AiAssistantTextMessage:
    return AiAssistantTextMessage(
        parts=parts,
        text=text,
    )


def create_ai_usage(
    input_tokens: int = 1,
    output_tokens: int = 1,
    total_tokens: int = 1,
    cost: Decimal | None = None,
) -> AiUsage:
    return AiUsage(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        cost=cost,
    )


def create_ai_generation_metadata(
    started_at: datetime = datetime(2026, 11, 28, 19, 30, 0),
    completed_at: datetime = datetime(2026, 11, 28, 19, 30, 0),
    elapsed_second: float = 1.0,
    usage: AiUsage = create_ai_usage(),
    finish_reason: AiFinishReason | None = None,
    tool_calls: AiToolCallGroup | None = create_ai_tool_call_group(),
) -> AiGenerationMetadata:
    return AiGenerationMetadata(
        started_at=started_at,
        completed_at=completed_at,
        elapsed_second=elapsed_second,
        usage=usage,
        finish_reason=finish_reason,
        tool_calls=tool_calls,
    )


def create_ai_generate_text_result(
    message: AiAssistantTextMessage = create_ai_assistant_text_message(),
    metadata: AiGenerationMetadata = create_ai_generation_metadata(),
    conversation: ConversationSchema = create_conversation_schema(),
) -> AiGenerateTextResult:
    return AiGenerateTextResult(
        message=message,
        metadata=metadata,
        conversation=conversation,
    )


def create_ai_embedding_result(
    vector: Sequence[Sequence[float]] = [],
    metadata: AiGenerationMetadata = create_ai_generation_metadata(),
) -> AiEmbeddingResult:
    return AiEmbeddingResult(
        vector=vector,
        metadata=metadata,
    )


def create_route_node(
    registry: PydanticAiModelRegistry = create_pydantic_ai_model_registry(),
    retry_option: RetryOption = create_retry_option(),
) -> RouteNode:
    return RouteNode(
        registry=registry,
        retry_option=retry_option,
    )


def create_model_route(
    nodes: tuple[RouteNode, ...] = (create_route_node(),),
) -> ModelRoute:
    return ModelRoute(
        nodes=nodes,
    )


def create_model_routes(
    routes: Mapping[ModelRouteId, ModelRoute] = {},
) -> ModelRoutes:
    return ModelRoutes(
        routes=routes,
    )


def create_ai_model_context(
    headers: Mapping[str, str] | None = None,
) -> AiModelContext:
    return AiModelContext(
        headers=headers,
    )


def create_ai_execution_context(
    headers: Mapping[str, str] | None = None,
    temperature: float | None = None,
    retry_option: RetryOption | None = create_retry_option(),
    max_tokens: int | None = 1,
) -> AiExecutionContext:
    return AiExecutionContext(
        headers=headers,
        temperature=temperature,
        retry_option=retry_option,
        max_tokens=max_tokens,
    )


def create_pydantic_ai_messages(
    instructions: AgentInstructions = None,
    user_prompt: Sequence[UserContent] = [],
    message_history: Sequence[ModelMessage] | None = None,
) -> PydanticAiMessages:
    return PydanticAiMessages(
        instructions=instructions,
        user_prompt=user_prompt,
        message_history=message_history,
    )


def create_google_api_config(
    api_key: str = "test",
) -> GoogleApiConfig:
    return GoogleApiConfig(
        api_key=api_key,
    )


def create_ai_configuration(
    model_routes: ModelRoutes = create_model_routes(),
    retry_observer: RetryObserver | None = None,
) -> AiConfiguration:
    return AiConfiguration(
        model_routes=model_routes,
        retry_observer=retry_observer,
    )


def create_tool_loop_policy_max_steps(
    max_steps: int = 1,
) -> ToolLoopPolicyMaxSteps:
    return ToolLoopPolicyMaxSteps(
        max_steps=max_steps,
    )


def create_tool_loop_policy_until_tool_called(
    tool_name: str = "test",
) -> ToolLoopPolicyUntilToolCalled:
    return ToolLoopPolicyUntilToolCalled(
        tool_name=tool_name,
    )


def create_tool_loop_policy_until_finished() -> ToolLoopPolicyUntilFinished:
    return ToolLoopPolicyUntilFinished()


def create_tool_config(
    tool_loop_policy: ToolLoopPolicy = create_tool_loop_policy_max_steps(),
    tools: Sequence[AiTool[Any, Any, Any]] = [],
) -> ToolConfig:
    return ToolConfig(
        tool_loop_policy=tool_loop_policy,
        tools=tools,
    )


def create_generate_text_params(
    key: AiModelKey = AiModelKey.FAST,
    execution: AiExecutionContext | None = create_ai_execution_context(),
    tool: ToolConfig | None = create_tool_config(),
) -> GenerateTextParams:
    return GenerateTextParams(
        key=key,
        execution=execution,
        tool=tool,
    )


def create_stream_text_params(
    key: AiModelKey = AiModelKey.FAST,
    execution: AiExecutionContext | None = create_ai_execution_context(),
    tool: ToolConfig | None = create_tool_config(),
) -> StreamTextParams:
    return StreamTextParams(
        key=key,
        execution=execution,
        tool=tool,
    )


def create_routing_error(
    message: str = "test",
    route_id: ModelRouteId | None = None,
    route_table_id: ModelRouteTableId | None = None,
    details: Mapping[str, object] | None = None,
) -> RoutingError:
    return RoutingError(
        message=message,
        route_id=route_id,
        route_table_id=route_table_id,
        details=details,
    )


def create_public_error(
    code: str = "test",
    message: str = "test",
    retryable: bool = False,
) -> PublicError:
    return PublicError(
        code=code,
        message=message,
        retryable=retryable,
    )


def create_tool_failure_result(
    error: PublicError = create_public_error(),
) -> ToolFailureResult:
    return ToolFailureResult(
        error=error,
    )
