from gyomu_ai.execution.context import AiExecutionContext
from gyomu_ai.provider.pydantic_ai.model_settings import build_model_settings


class TestBuildModelSettings:
    def test_returns_none_when_execution_context_is_none(self) -> None:
        result = build_model_settings(execution_context=None)

        assert result is None

    def test_returns_none_when_no_settings_are_present(self) -> None:
        execution_context = AiExecutionContext()

        result = build_model_settings(execution_context=execution_context)

        assert result is None

    def test_returns_temperature_when_temperature_is_set(self) -> None:
        execution_context = AiExecutionContext(temperature=0.7)

        result = build_model_settings(execution_context=execution_context)

        assert result == {"temperature": 0.7}

    def test_returns_max_tokens_when_max_tokens_is_set(self) -> None:
        execution_context = AiExecutionContext(max_tokens=1000)

        result = build_model_settings(execution_context=execution_context)

        assert result == {"max_tokens": 1000}

    def test_returns_all_settings_when_all_settings_are_set(self) -> None:
        execution_context = AiExecutionContext(
            temperature=0.7,
            max_tokens=1000,
        )

        result = build_model_settings(execution_context=execution_context)

        assert result == {
            "temperature": 0.7,
            "max_tokens": 1000,
        }

    def test_preserves_zero_values(self) -> None:
        execution_context = AiExecutionContext(
            temperature=0.0,
            max_tokens=0,
        )

        result = build_model_settings(execution_context=execution_context)

        assert result == {
            "temperature": 0.0,
            "max_tokens": 0,
        }
