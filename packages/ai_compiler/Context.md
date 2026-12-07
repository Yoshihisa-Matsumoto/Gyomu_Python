# Gyomu AI Compiler

## Repository Overview

The `gyomu-ai-compiler` package serves as the compilation and execution infrastructure for AI processing within the Gyomu project. Its primary responsibility is to transform AI processing definitions and contexts provided by upper-level packages into structured components such as routes, prompts, execution strategies, and validation mechanisms. 

The package operates through specialized AI-driven compilation pipelines and rendering engines, utilizing structured schemas, context models, and execution workflows to execute consistent AI processing via `gyomu-ai`.

## Package Responsibilities

- Provide AI-powered pipelines for compiling and transforming source code documentation, context, and project metadata.
- Define data schemas and context models for deterministic AI code analysis and generation plans.
- Render conversation messages and structured prompts for various documentation and context sections.
- Execute translation and update operations with built-in retry support, state handling, and validation formatting.

## Architecture

The package is organized into independent pipeline directories under `src/gyomu_ai_compiler/pipelines/`, each separating concerns into distinct execution, context, schema, and rendering areas.

- **`src/gyomu_ai_compiler/pipelines/docstring_update/`**: Contains the `schema` and `context` directories. The schema components define data structures for deterministic update plans and actions covering summaries, descriptions, parameters, raises, and returns. The context components model declaration and file contexts used during Python docstring generation and updates.
- **`src/gyomu_ai_compiler/pipelines/translation/executor/`**: Manages the execution phase of the translation pipeline. It coordinates document content translation through AI routing, prompt building, temporary state handling, retry mechanisms, and validation issue formatting.
- **`src/gyomu_ai_compiler/pipelines/llm_context/renderer/`**: Responsible for building conversation messages and user data structures across sections like architecture, design principles, editing rules, constraints, and overview by mapping section IDs to prompt builder functions.
- **`src/gyomu_ai_compiler/pipelines/readme/renderer/`**: Handles the rendering of README pipeline sections using modular mappings to coordinate conversation message and user data generation across architectural, dependency, development, and overview modules.

## Design Principles

- Enforce strict separation of concerns by routing all interactions through execution mechanisms rather than accessing AI models or providers directly, preventing provider-specific dependencies and implementation details from leaking upward.
- Isolate AI task logic from model configurations using logical routes, enabling infrastructure adjustments without impacting core processing implementations or embedding application-specific business logic into routing layers.
- Consolidate prompt compilation and context assembly within dedicated compiler components to manage instructions consistently and prevent provider-specific logic from entering the pipeline.
- Mandate the validation of all AI outputs through defined schemas and validators before consumption, mitigating risks associated with unverified data propagation.
- Standardize execution reliability and diagnostics by utilizing centralized retry strategies and structuring errors with explicit execution phase telemetry.

## Important Constraints

- Do not directly call AI models or providers; use `gyomu-ai`.
- Do not expose provider-specific SDKs or implementation details.
- Do not pass unverified AI outputs to downstream processes.
- Do not introduce application-specific business logic into route or prompt construction processes.
- Do not persist AI execution results into compiler-specific persistence formats.
- Do not create architectures where upper packages are aware of AI provider or SDK details.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, limiting their scope and justification when necessary.
- Define and validate external boundary data, configuration, and persisted records using explicit Pydantic models.
- Use appropriate data structures such as dataclasses for internal states.
- Do not duplicate data structures or constraints for the same concept across multiple locations.
- Represent expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them to signal expected failures.
- Design packages with clear responsibilities and unidirectional dependencies from workflows to lower-level features.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than internal implementation details.
- Use Protocol and constructor injection to declare contracts for external dependencies and replaceable operations.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate input and output operations involving the file system, external services, and LLMs from business logic.
- Treat AI outputs as untrusted data and validate them with Pydantic models before use.
- Encapsulate AI provider-specific APIs and types behind adapters at infrastructure boundaries.
- Design interfaces that decouple AI execution, routing, fallback, and retry concerns from callers.
- Use structured data such as concepts and analysis results as inputs for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Generate documents through structured intermediate representations like Document rather than assembling Markdown strings directly.
- Treat source-derived concepts and human-managed knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use actual temporary directories and fixtures for file system tests, mocking only external service dependencies.
- Mock dependencies based on public interfaces rather than internal implementation details.
- Consolidate shareable logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Maintain existing naming conventions, package structures, and minimal change scopes.
- Pass all repository checks including ruff, mypy, and pytest.

## Navigation

This document provides a high-level overview of the package concept, responsibilities, and design decisions.

For more detailed information, refer to the following documents:



- **Architecture Documentation**
  Describes the internal architecture, major components, dependencies, and design decisions of this package.

- **API Reference**
  Describes public APIs, exported modules, and usage patterns.

- **Technical Documentation**
  Describes technical details, configuration, dependencies, and implementation-specific information.

- **Development Guide**
  Describes development workflows, coding conventions, testing strategies, and contribution guidelines.

- **Project Knowledge**
  Contains additional knowledge maintained by developers, including constraints, rationale, terminology, and operational guidelines.


When modifying this package, review the relevant documentation before making changes to preserve the intended responsibilities and architectural boundaries.
