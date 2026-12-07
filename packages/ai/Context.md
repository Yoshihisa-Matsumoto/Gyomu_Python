# Gyomu AI

## Repository Overview

Gyomu AI is a Python library that serves as an abstraction and integration layer over Pydantic AI within the Gyomu project. Its primary responsibility is to provide a unified execution foundation that absorbs differences across AI providers and SDKs. By centralizing AI execution, model routing, retries, fallbacks, and error handling, the package ensures that consumer packages do not depend directly on specific AI providers or SDKs.

## Package Responsibilities

- Integrate Pydantic AI models, prompts, agents, and tool mappings into standardized AI abstractions.
- Manage execution environments, parameters, policies, and result structures for AI operations.
- Define and execute AI tools with support for success and failure result handling.
- Provide model identification keys, routing registries, and custom routing error exceptions.

## Architecture

The package is structurally organized around several core directories within `src/gyomu_ai/`:

- **`src/gyomu_ai/model`**: Serves as the foundational layer, defining core type aliases and enumeration keys (such as `AiModelKey` and `BucketId`) used across the application to identify AI models and buckets.
- **`src/gyomu_ai/execution`**: Manages runtime parameters, execution context, model context, configuration policies, observers, and result structures. Execution parameter configurations and contexts support AI model invocation, while execution results capture outputs, metadata, and token usage from operations.
- **`src/gyomu_ai/tool`**: Houses core domain logic for AI tool execution, including configurations, results, and public error-handling structures.
- **`src/gyomu_ai/error`**: Contains custom exception classes specifically for model routing and route table operations.
- **`src/gyomu_ai/provider/pydantic_ai`**: Implements the Pydantic AI provider integration, handling model registries, agent creation, prompt building, model execution, routing, configuration of Google API access, and mapping utilities for results, errors, and tools.

## Design Principles

- Abstracts AI provider SDKs behind Gyomu's interfaces to prevent consumers from depending on provider-specific implementation details and APIs.
- Centralizes AI request execution, routing, retry strategies, and fallback mechanisms to unify execution control and eliminate redundant implementations by consumers.
- Standardizes provider-specific responses into unified results to conceal underlying provider differences from upper layers.
- Represents execution failures as structured errors containing diagnostic context such as causes and execution phases rather than relying on raw exceptions or strings.
- Strictly enforces architectural boundaries by excluding application-specific business logic from the package.

## Important Constraints

- Do not expose APIs that depend on specific AI providers or SDKs to consumers.
- Do not expose provider-specific implementation details to consumers.
- Do not implement application-specific business logic outside of AI execution.
- Represent AI execution failures as structured errors rather than raw exceptions or strings.
- Encapsulate retry and fallback execution control to prevent duplicate implementation by consumers.

## Editing Rules

- Explicitly specify argument and return types for public APIs and main application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any or suppressing type checkers, and limit their scope and reason when necessary.
- Define and validate structured data at external boundaries, persistent storage, and file formats using Pydantic models.
- Use appropriate data structures such as dataclasses for internal state representation.
- Do not duplicate data structures or constraints of the same concept across multiple locations.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Avoid using exceptions to implicitly communicate expected failures, and handle exceptions appropriately at boundaries.
- Design packages with clear responsibilities and direct dependencies from higher-level workflows to lower-level functions.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than their internal implementation details.
- Use Protocols and constructor injection to declare contracts for external dependencies and interchangeable processing.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement operations without side effects as pure functions wherever possible.
- Separate I/O with the file system, external services, and LLMs from business logic.
- Validate AI outputs with Pydantic models before use, treating them as untrusted input.
- Enclose AI provider-specific APIs and types within adapters and infrastructure boundaries.
- Design interfaces that separate AI execution, routing, fallback, and retry from callers.
- Use structured data such as concepts and analysis results as inputs for documentation generation.
- Treat document composition, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document rather than assembling Markdown strings directly.
- Treat source-code-derived concepts and human-managed knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for file system tests, mocking only uncontrollable external dependencies.
- Align mock dependencies with public interfaces without over-relying on internal implementation details or call counts.
- Consolidate shareable logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles, keeping change scopes minimal.
- Maintain code that passes established checks and tests including ruff, mypy, and pytest.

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
