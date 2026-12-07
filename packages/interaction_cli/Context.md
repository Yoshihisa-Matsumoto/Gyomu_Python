# Gyomu Interaction CLI

## Repository Overview

The `gyomu-interaction-cli` package provides the foundation for executing user interactions required by Gyomu within a command-line environment. Its primary responsibility is to handle direct input, selections, confirmations, and document editing sessions based on common requirements. 

By centralizing interaction execution within an Executor and separating diverse dialogue methods from their execution control, the package prevents upper-level processes from depending directly on individual CLI input libraries or editor launch methods, thereby ensuring a consistent user interaction structure across the CLI environment.

## Package Responsibilities

- Provide command-line interface interaction capabilities for user input and workflow coordination.
- Manage interactive document editing sessions via external editors.
- Configure and maintain text editor settings for user interactions.

## Architecture

The package is structured hierarchically around the `src/gyomu_interaction_cli` directory, which serves as the core architectural area for command-line interface interaction capabilities. This top-level directory coordinates execution logic for user interactions—such as confirmation, direct interaction loops, document editing sessions, and selection requests—and manages overall interaction flows.

Within this core structure, the `src/gyomu_interaction_cli/editor` subdirectory acts as a specialized lower-level component. It is responsible for defining text editor configuration models and predefined editor settings, specifically supplying structures like `TextEditorConfig` and default settings such as `VSCODE_SETTING` that support document interaction workflows managed by the parent CLI module.

## Design Principles

- Isolate user interactions into dedicated modules for direct input, selection, confirmation, and document editing, ensuring clear separation of responsibilities.
- Centralize interaction execution through an executor to abstract CLI-specific implementation details and prevent their leakage into higher-level business logic.
- Define explicit contracts for external editor integration to decouple invocation methods and implementation dependencies from upper-layer processing.
- Explicitly distinguish user cancellations and input interruptions from normal results to handle exceptional control flows properly.
- Maintain strict type safety and explicit definitions across all public interfaces and data models without relying on specific external libraries or AI providers.

## Important Constraints

- Do not mix CLI-specific input handling or prompt display implementations directly into upper-level business logic.
- Do not require callers that request interactions to directly depend on specific CLI input libraries.
- Do not indiscriminately aggregate direct input, selection, confirmation, and document editing processes into a single module.
- Do not mix interaction execution control with the implementation of individual dialogue methods unnecessarily.
- Do not directly depend concrete external editor implementations in upper-level processes that request document editing.
- Do not implicitly treat user cancellations or input interruptions as successful input results.
- Do not embed application-specific business judgment or workflow control into CLI interaction processing.
- Do not handle configuration management, source code analysis, or file business data management unrelated to interaction execution.
- Do not directly depend on specific AI providers or models.

## Editing Rules

- Explicitly specify argument and return types for public APIs and main application logic.
- Maintain type-safe implementations conforming to strict mypy settings.
- Avoid Any and type-checking suppression; limit their scope and reason when necessary.
- Define and validate structured data at external and internal boundaries using Pydantic models or explicit schemas.
- Use dataclasses or appropriate data structures for internal state representation.
- Do not define the same concept or constraint redundantly across multiple locations.
- Represent expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at system boundaries rather than using them for expected failure control flows.
- Design package dependencies to flow from higher-level workflows to lower-level features without circular dependencies.
- Depend only on public APIs of other packages rather than internal implementation details.
- Use Protocols and constructor injection to specify contracts for external dependencies and interchangeable logic.
- Design for current responsibilities and changes rather than speculative future abstractions.
- Implement operations without side effects as pure functions where possible.
- Isolate side effects such as file system, external services, and LLM interactions from business logic.
- Validate AI outputs with schemas before use and treat them as untrusted input.
- Encapsulate AI provider-specific APIs and types behind adapters and infrastructure boundaries.
- Design AI interfaces to separate execution control from business logic and hide implementation details from callers.
- Use structured data like Concepts as input for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of assembling Markdown strings directly.
- Maintain source-derived Concepts and human-managed Knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating LLM and external service dependencies.
- Use actual temporary directories or fixtures for file system tests, mocking only necessary external services.
- Mock dependencies based on actual public interfaces rather than internal implementation details.
- Consolidate shared logic into existing appropriate packages instead of duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles while keeping change scopes minimal.
- Pass all defined repository checks and tests including ruff, mypy, and pytest.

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
