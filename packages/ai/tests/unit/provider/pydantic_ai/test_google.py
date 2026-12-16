from pathlib import Path

import pytest
from gyomu_ai.execution.context import AiModelContext
from gyomu_ai.provider.pydantic_ai.ai_model import PydanticAiModelRegistry
from gyomu_ai.provider.pydantic_ai.google import (
    GoogleApiConfig,
    create_default_pydantic_ai_model_registry,
    create_google_embedding,
    create_google_model,
    create_pydantic_ai_model_registry,
)
from gyomu_schema.error.config import ConfigError
from gyomu_schema.utility.serialization import _assert_json_round_trip
from pydantic_ai import Embedder
from pydantic_ai.embeddings.google import GoogleEmbeddingModel
from pydantic_ai.models import Model

from packages.ai.test_support.helpers import create_google_api_config


class TestGoogleApiConfig:
    def test(self) -> None:
        _assert_json_round_trip(GoogleApiConfig, create_google_api_config())


class TestCreateGoogleModel:
    def test_creates_model(self) -> None:
        factory = create_google_model(
            "gemini-3.5-flash-lite",
            GoogleApiConfig(api_key="test-api-key"),
        )

        model = factory.create_model(AiModelContext())

        assert isinstance(model, Model)


class TestCreateGoogleEmbedding:
    def test_creates_embedder(self) -> None:
        factory = create_google_embedding(
            "gemini-embedding-001",
            GoogleApiConfig(api_key="test-api-key"),
        )

        embedder = factory.create_embedder(AiModelContext())

        assert isinstance(embedder, Embedder)
        assert isinstance(embedder.model, GoogleEmbeddingModel)


class TestCreatePydanticAiModelRegistry:
    def test_creates_registry(
        self,
    ) -> None:
        setting = GoogleApiConfig(
            api_key="test-api-key",
        )

        registry = create_pydantic_ai_model_registry(setting)

        assert isinstance(registry, PydanticAiModelRegistry)

        assert isinstance(
            registry.fast.create_model(AiModelContext()),
            Model,
        )
        assert isinstance(
            registry.smart.create_model(AiModelContext()),
            Model,
        )
        assert isinstance(
            registry.reasoning.create_model(AiModelContext()),
            Model,
        )
        assert isinstance(
            registry.vision.create_model(AiModelContext()),
            Model,
        )
        assert isinstance(
            registry.embedding.create_embedder(AiModelContext()),
            Embedder,
        )


class TestCreateDefaultPydanticAiModelRegistry:
    def test_creates_registry(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv(
            "GEMINI_API_KEY",
            "test-api-key",
        )

        registry = create_default_pydantic_ai_model_registry()

        assert isinstance(registry, PydanticAiModelRegistry)

    def test_raises_when_api_key_is_missing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        monkeypatch.delenv(
            "GEMINI_API_KEY",
            raising=False,
        )

        with pytest.raises(ConfigError):
            create_default_pydantic_ai_model_registry(dot_env_path=tmp_path / ".env")
