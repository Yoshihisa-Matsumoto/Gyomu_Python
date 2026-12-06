from collections.abc import Mapping
from datetime import date, datetime
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from gyomu_schema.config.config_loader_option import (
    BaseFileLoaderOption,
    EnvironmentLoaderOption,
    JsonLoaderOption,
    TomlLoaderOption,
    YamlLoaderOption,
)
from gyomu_schema.conversation.conversation import ConversationSchema
from gyomu_schema.conversation.message import (
    AiTextPart,
    MessagePart,
    MessageRole,
    MessageSchema,
)
from gyomu_schema.db.config import DbConfig
from gyomu_schema.error.ai import (
    AiError,
    AiErrorPhase,
    AiErrorResolution,
    AiFailResolution,
    AiFallbackResolution,
    AiOperation,
    AiRetryAfter,
    AiRetryExponential,
    AiRetryImmediate,
    AiRetryResolution,
    AiRetryStrategy,
)
from gyomu_schema.error.base import BaseError
from gyomu_schema.error.config import ConfigError, ConfigPhase, ConfigSource
from gyomu_schema.error.database import DatabaseError
from gyomu_schema.error.gyomu import GyomuError, GyomuErrorReason
from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.timeout import GyomuTimeoutError
from gyomu_schema.error.translation import TranslationError, TranslationPhase
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.gyomu.user import User
from gyomu_schema.logger.config import LoggerConfig, LogLevel
from gyomu_schema.market_holiday import MarketHoliday
from gyomu_schema.option.analysis import AnalysisDebugInfoOption, AnalysisOption
from gyomu_schema.option.concept import (
    ConceptActionOption,
    ConceptDebugInfoOption,
    ConceptOption,
)
from gyomu_schema.option.execution import ExecutionOption
from gyomu_schema.option.retry import RetryOption, RetryParameter
from gyomu_schema.option.update import (
    UpdateActionOption,
    UpdateDebugInfoOption,
    UpdateOption,
)
from gyomu_schema.parameter.parameter_master import (
    ParameterMaster,
    ParameterMasterBase,
    ParameterMasterCreate,
    ParameterMasterUpdate,
)
from gyomu_schema.schemas.interaction.result import InteractionCancelled
from gyomu_schema.schemas.python.types import ProjectRelativePath, WorkspaceRelativePath
from gyomu_schema.schemas.snapshot.types import (
    FileAdded,
    FileChange,
    FileDeleted,
    FileSnapshot,
    FileUpdated,
    ProjectSnapshot,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_schema.utility.execution_timer import ExecutionTimer

FIXTURES_ROOT = FullPath(Path(__file__).parent / "fixtures")

print("LOADED DOCSTRING TESTS.HELPERS")


def create_gyomu_io_error(
    message: str = "test",
    layer: IOLayer = IOLayer.FILESYSTEM,
    operation: IOOperation = IOOperation.WRITE,
    target: str | None = None,
    retryable: bool = False,
    reason: str | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> GyomuIoError:
    return GyomuIoError(
        message=message,
        layer=layer,
        operation=operation,
        target=target,
        retryable=retryable,
        reason=reason,
        context=context,
        details=details,
    )


def create_gyomu_error(
    message: str = "error",
    operation: str = "test operation",
    domain: str = "test domain",
    reason: GyomuErrorReason = "external_failure",
    retryable: bool = False,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> GyomuError:
    return GyomuError(
        message=message,
        operation=operation,
        domain=domain,
        reason=reason,
        retryable=retryable,
        context=context,
        details=details,
    )


def create_config_error(
    message: str = "config error",
    phase: ConfigPhase = "load",
    source: ConfigSource = "json",
    schema: object | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> ConfigError:
    return ConfigError(
        message=message,
        phase=phase,
        source=source,
        schema=schema,
        context=context,
        details=details,
    )


def create_validation_error(
    message: str = "test",
    location: tuple[str | int, ...] | None = None,
    input: object | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> ValidationError:
    return ValidationError(
        message=message,
        location=location,
        input=input,
        context=context,
        details=details,
    )


def create_retry_option(
    max_attempts: int | None = None,
) -> RetryOption:
    return RetryOption(
        max_attempts=max_attempts,
    )


def create_conversation_schema(
    system: MessageSchema | None = None,
    messages: tuple[MessageSchema, ...] = (),
    request: MessageSchema | None = None,
) -> ConversationSchema:
    return ConversationSchema(
        system=system,
        messages=messages,
        request=request,
    )


def create_file_snapshot(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(
        Path("src/test.py")
    ),
    raw_hash: str = "ABCDEF",
    modified_at: datetime = datetime.now(),
) -> FileSnapshot:
    return FileSnapshot(
        project_relative_path=project_relative_path,
        raw_hash=raw_hash,
        modified_at=modified_at,
    )


def create_project_snapshot(
    project_root: WorkspaceRelativePath = WorkspaceRelativePath(
        Path("packages/temp_project")
    ),
    files: tuple[FileSnapshot, ...] = (),
) -> ProjectSnapshot:
    return ProjectSnapshot(
        project_root=project_root,
        files=files,
    )


def create_interaction_cancelled() -> InteractionCancelled:
    return InteractionCancelled()


def create_execution_timer(
    started_at: datetime = datetime(2026, 11, 28),
    _started_monotonic: float = 1.0,
) -> ExecutionTimer:
    return ExecutionTimer(
        started_at=started_at,
        _started_monotonic=_started_monotonic,
    )


def create_market_holiday(
    id: UUID = uuid4(),
    market: str = "test",
    holiday: date = date(2026, 11, 28),
) -> MarketHoliday:
    return MarketHoliday(
        id=id,
        market=market,
        holiday=holiday,
    )


def create_parameter_master_base(
    item_key: str = "test",
    item_value: str = "test",
    item_fromdate: str | None = None,
) -> ParameterMasterBase:
    return ParameterMasterBase(
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
    )


def create_parameter_master(
    item_key: str = "test",
    item_value: str = "test",
    item_fromdate: str | None = None,
    id: UUID = uuid4(),
) -> ParameterMaster:
    return ParameterMaster(
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
        id=id,
    )


def create_parameter_master_create(
    item_key: str = "test",
    item_value: str = "test",
    item_fromdate: str | None = None,
) -> ParameterMasterCreate:
    return ParameterMasterCreate(
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
    )


def create_parameter_master_update(
    id: UUID = uuid4(),
    item_key: str | None = None,
    item_value: str | None = None,
    item_fromdate: str | None = None,
) -> ParameterMasterUpdate:
    return ParameterMasterUpdate(
        id=id,
        item_key=item_key,
        item_value=item_value,
        item_fromdate=item_fromdate,
    )


def create_user(
    user_id: str = "test",
) -> User:
    return User(
        user_id=user_id,
    )


def create_update_debug_info_option(
    dump_to_file: bool = False,
    keyword: str | None = None,
    trace: bool = False,
    docstring_update_context: bool = False,
    docstring_update_plan: bool = False,
    merge_plan: bool = False,
    updated_symbol_docstring: bool = False,
    rendered_symbol_docstring: bool = False,
    file_update_plan: bool = False,
) -> UpdateDebugInfoOption:
    return UpdateDebugInfoOption(
        dump_to_file=dump_to_file,
        keyword=keyword,
        trace=trace,
        docstring_update_context=docstring_update_context,
        docstring_update_plan=docstring_update_plan,
        merge_plan=merge_plan,
        updated_symbol_docstring=updated_symbol_docstring,
        rendered_symbol_docstring=rendered_symbol_docstring,
        file_update_plan=file_update_plan,
    )


def create_update_action_option(
    no_llm_request: bool = False,
    no_update_docstring: bool = False,
) -> UpdateActionOption:
    return UpdateActionOption(
        no_llm_request=no_llm_request,
        no_update_docstring=no_update_docstring,
    )


def create_gyomu_timeout_error(
    message: str = "test",
    action: str = "test",
    timeout_seconds: float = 1.0,
    interval_seconds: float | None = None,
    elapsed_seconds: float | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> GyomuTimeoutError:
    return GyomuTimeoutError(
        message=message,
        action=action,
        timeout_seconds=timeout_seconds,
        interval_seconds=interval_seconds,
        elapsed_seconds=elapsed_seconds,
        context=context,
        details=details,
    )


def create_concept_debug_info_option(
    dump_to_file: bool = False,
    keyword: str | None = None,
    trace: bool = False,
    directory_concept: bool = False,
    package_concept: bool = False,
    package_analysis: bool = False,
    readme_sections: bool = False,
    llm_context_sections: bool = False,
) -> ConceptDebugInfoOption:
    return ConceptDebugInfoOption(
        dump_to_file=dump_to_file,
        keyword=keyword,
        trace=trace,
        directory_concept=directory_concept,
        package_concept=package_concept,
        package_analysis=package_analysis,
        readme_sections=readme_sections,
        llm_context_sections=llm_context_sections,
    )


def create_concept_action_option(
    no_llm_request: bool = False,
    write_to_temp_folder: bool = False,
) -> ConceptActionOption:
    return ConceptActionOption(
        no_llm_request=no_llm_request,
        write_to_temp_folder=write_to_temp_folder,
    )


def create_database_error(
    message: str = "test",
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> DatabaseError:
    return DatabaseError(
        message=message,
        context=context,
        details=details,
    )


def create_execution_option(
    no_llm_request: bool = False,
) -> ExecutionOption:
    return ExecutionOption(
        no_llm_request=no_llm_request,
    )


def create_logger_config(
    level: LogLevel = LogLevel.INFO,
    console_enabled: bool = False,
    log_directory: Path | None = None,
    log_filename: str | None = None,
    timestamped_filename: bool = False,
) -> LoggerConfig:
    return LoggerConfig(
        level=level,
        console_enabled=console_enabled,
        log_directory=log_directory,
        log_filename=log_filename,
        timestamped_filename=timestamped_filename,
    )


def create_db_config(
    connection_string: str = "test",
) -> DbConfig:
    return DbConfig(
        connection_string=connection_string,
    )


def create_translation_error(
    message: str = "test",
    phase: TranslationPhase = "translate",
    section_id: str = "test",
    content_type: str = "test",
    translation_id: int | None = None,
    validation_code: str | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> TranslationError:
    return TranslationError(
        message=message,
        phase=phase,
        section_id=section_id,
        content_type=content_type,
        translation_id=translation_id,
        validation_code=validation_code,
        context=context,
        details=details,
    )


def create_ai_retry_immediate() -> AiRetryImmediate:
    return AiRetryImmediate()


def create_ai_retry_exponential() -> AiRetryExponential:
    return AiRetryExponential()


def create_ai_retry_after(
    delay_second: float = 1.0,
) -> AiRetryAfter:
    return AiRetryAfter(
        delay_second=delay_second,
    )


def create_ai_retry_resolution(
    strategy: AiRetryStrategy = AiRetryImmediate(),
) -> AiRetryResolution:
    return AiRetryResolution(
        strategy=strategy,
    )


def create_ai_fallback_resolution() -> AiFallbackResolution:
    return AiFallbackResolution()


def create_ai_fail_resolution() -> AiFailResolution:
    return AiFailResolution()


def create_ai_error(
    message: str = "test",
    operation: AiOperation = AiOperation.GENERATE,
    model_key: str | None = None,
    model: str | None = None,
    phase: AiErrorPhase = AiErrorPhase.REQUEST,
    resolution: AiErrorResolution = AiFailResolution(),
    status_code: int | None = None,
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> AiError:
    return AiError(
        message=message,
        operation=operation,
        model_key=model_key,
        model=model,
        phase=phase,
        resolution=resolution,
        status_code=status_code,
        context=context,
        details=details,
    )


def create_concept_option(
    debug_info: ConceptDebugInfoOption = create_concept_debug_info_option(),
    no_check_cache: bool = False,
    action: ConceptActionOption = create_concept_action_option(),
    target_folder: ProjectRelativePath | None = None,
    changed_files: tuple[FileChange, ...] | None = None,
) -> ConceptOption:
    return ConceptOption(
        debug_info=debug_info,
        no_check_cache=no_check_cache,
        action=action,
        target_folder=target_folder,
        changed_files=changed_files,
    )


def create_environment_loader_option(
    variables: Mapping[str, str] = {},
    use_dot_env: bool = False,
    dot_env_path: Path | None = None,
) -> EnvironmentLoaderOption:
    return EnvironmentLoaderOption(
        variables=variables,
        use_dot_env=use_dot_env,
        dot_env_path=dot_env_path,
    )


def create_base_file_loader_option(
    file_path: Path = Path("src"),
) -> BaseFileLoaderOption:
    return BaseFileLoaderOption(
        file_path=file_path,
    )


def create_json_loader_option(
    file_path: Path = Path("src"),
) -> JsonLoaderOption:
    return JsonLoaderOption(
        file_path=file_path,
    )


def create_yaml_loader_option(
    file_path: Path = Path("src"),
) -> YamlLoaderOption:
    return YamlLoaderOption(
        file_path=file_path,
    )


def create_toml_loader_option(
    file_path: Path = Path("src"),
) -> TomlLoaderOption:
    return TomlLoaderOption(
        file_path=file_path,
    )


def create_update_option(
    debug_info: UpdateDebugInfoOption = create_update_debug_info_option(),
    no_check_cache: bool = False,
    action: UpdateActionOption = create_update_action_option(),
) -> UpdateOption:
    return UpdateOption(
        debug_info=debug_info,
        no_check_cache=no_check_cache,
        action=action,
    )


def create_base_error(
    message: str = "test",
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> BaseError:
    return BaseError(
        message=message,
        context=context,
        details=details,
    )


def create_ai_text_part(
    type: Literal["text"] = "text",
    text: str = "test",
) -> AiTextPart:
    return AiTextPart(
        type=type,
        text=text,
    )


def create_message_schema(
    id: UUID = uuid4(),
    role: MessageRole = MessageRole.system,
    parts: tuple[MessagePart, ...] = (),
    created_at: datetime = datetime(2026, 11, 28),
) -> MessageSchema:
    return MessageSchema(
        id=id,
        role=role,
        parts=parts,
        created_at=created_at,
    )


def create_analysis_debug_info_option(
    dump_to_file: bool = False,
    keyword: str | None = None,
    trace: bool = False,
) -> AnalysisDebugInfoOption:
    return AnalysisDebugInfoOption(
        dump_to_file=dump_to_file,
        keyword=keyword,
        trace=trace,
    )


def create_analysis_option(
    debug_info: AnalysisDebugInfoOption = create_analysis_debug_info_option(),
    no_check_cache: bool = False,
) -> AnalysisOption:
    return AnalysisOption(
        debug_info=debug_info,
        no_check_cache=no_check_cache,
    )


def create_file_added(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    current: FileSnapshot = create_file_snapshot(),
    type: Literal["added"] = "added",
) -> FileAdded:
    return FileAdded(
        project_relative_path=project_relative_path,
        current=current,
        type=type,
    )


def create_file_updated(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    previous: FileSnapshot = create_file_snapshot(),
    current: FileSnapshot = create_file_snapshot(),
    type: Literal["updated"] = "updated",
) -> FileUpdated:
    return FileUpdated(
        project_relative_path=project_relative_path,
        previous=previous,
        current=current,
        type=type,
    )


def create_file_deleted(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    previous: FileSnapshot = create_file_snapshot(),
    type: Literal["deleted"] = "deleted",
) -> FileDeleted:
    return FileDeleted(
        project_relative_path=project_relative_path,
        previous=previous,
        type=type,
    )


def create_retry_parameter(
    error: AiError = create_ai_error(),
    attempt: int = 1,
    delay_milliseconds: int = 1,
) -> RetryParameter:
    return RetryParameter(
        error=error,
        attempt=attempt,
        delay_milliseconds=delay_milliseconds,
    )
