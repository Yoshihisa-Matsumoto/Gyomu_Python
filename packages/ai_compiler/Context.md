# Gyomu AI Compiler

## Repository Overview

The `gyomu-ai-compiler` package serves as the compilation and execution infrastructure for AI processing within the Gyomu project. Its primary responsibility is to transform AI processing definitions and contexts provided by upper-level packages into structured components such as routes, prompts, execution strategies, and validation mechanisms. 

The package fulfills this architectural role by executing AI processing consistently through `gyomu-ai`. It utilizes specialized compilation pipelines and rendering engines supported by structured schemas, context models, and execution workflows to handle tasks including automated docstring updates, LLM context generation, README building, document translation, and concept analysis.

## Package Responsibilities

- Provide AI-powered pipelines for compiling and transforming source code documentation, context, and project metadata.
- Define data schemas and context models for deterministic AI code analysis and generation plans.
- Render conversation messages and structured prompts for various documentation and context sections.
- Execute translation and update operations with built-in retry support, state handling, and validation formatting.

## Architecture

The package is organized into specialized pipeline domains under `src/gyomu_ai_compiler/pipelines/`, each encapsulating distinct structural boundaries for code generation, documentation, and translation tasks.

- **Docstring Update Pipeline (`src/gyomu_ai_compiler/pipelines/docstring_update/`)**: Divided into `schema` and `context`. The context component models declaration and file contexts, while the schema component defines deterministic data structures, update plans, and actions for summaries, parameters, raises, and returns.
- **LLM Context Pipeline (`src/gyomu_ai_compiler/pipelines/llm_context/renderer`)**: Houses the renderer component, which maps section IDs to prompt builders to generate conversation messages and user data structures across architecture, design principles, editing rules, constraints, and overview sections.
- **README Pipeline (`src/gyomu_ai_compiler/pipelines/readme/renderer`)**: Provides rendering modules that coordinate section mappings to build conversation messages and user data structures across architectural, dependency, development, and overview modules.
- **Translation Pipeline (`src/gyomu_ai_compiler/pipelines/translation/executor`)**: Contains the executor component, which coordinates document content translation, manages retry logic, formats validation issues, and handles temporary translation states.

## Design Principles

- Decouple AI processing logic from AI providers by routing all requests through execution mechanisms and isolating model configurations to prevent provider lock-in and implementation dependencies.
- Separate AI tasks from underlying model topologies using explicit routes to minimize the impact of model changes on core processing implementations.
- Centralize prompt construction and context assembly within compilation layers while strictly prohibiting the introduction of provider-specific code or application-specific business logic.
- Mandate schema validation for all AI outputs to prevent unverified and uncertain data from propagating into downstream processing layers.
- Standardize execution control, retry strategies, and structured error handling with rich diagnostic metadata to avoid fragmented failure-handling implementations.
- Construct reusable pipeline components to facilitate the modular addition of new AI workflows without leaking SDK details to upper layers.

## Important Constraints

- Do not directly call AI models or providers; use `gyomu-ai`.
- Do not expose provider-specific SDKs or implementation details.
- Do not pass AI outputs to subsequent processing without validation.
- Do not introduce application-specific business logic into route or prompt construction logic.
- Do not save AI execution results to compiler-specific persistence formats.
- Do not create configurations where upper packages are aware of AI provider or SDK details.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations conforming to strict mypy settings.
- Avoid Any and type-checking suppression, restricting their scope and justification when necessary.
- Define and validate JSON, YAML, persisted data, and external boundary data using explicit Pydantic models.
- Use appropriate data structures like dataclasses for internal state representation.
- Do not duplicate the same conceptual data structures or constraints across multiple locations.
- Express expected failures explicitly using returns.Result, Success, and Failure.
- Do not use exceptions to implicitly communicate expected application failures; handle exceptions at boundaries.
- Design packages with clear responsibilities and direct dependencies from upper workflows to lower functions.
- Do not introduce circular dependencies between packages.
- Interact with other packages exclusively through their public APIs rather than internal implementation details.
- Use Protocol and constructor injection to specify contracts for external dependencies and interchangeable processing.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement stateless operations as pure functions whenever possible.
- Separate I/O with the file system, external services, and LLMs from business logic.
- Treat AI outputs as untrusted data and validate them with Pydantic models before use.
- Encapsulate AI provider-specific APIs and types within appropriate adapters or infrastructure boundaries.
- Design interfaces that separate AI execution, routing, fallback, and retry responsibilities from callers.
- Use structured data such as concepts and analysis results as inputs for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of building Markdown strings directly.
- Treat auto-derived code concepts and human-managed knowledge as independent sources of information.
- Update tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs or external services.
- Use temporary directories and fixtures for file system and project structure tests, mocking only controlled dependencies.
- Align mock dependencies with public interfaces rather than depending heavily on internal call counts or details.
- Consolidate shareable logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles, keeping change scopes minimal.
- Maintain a state that passes repository checks and tests including ruff, mypy, and pytest.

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
