# Gyomu Docstring

## Repository Overview

The `gyomu-docstring` package serves as the docstring management foundation for Gyomu, providing a structured mechanism to handle docstring documentation within Python source code. Its primary responsibility is to separate the processes of docstring analysis, update planning, and change application to achieve reproducible and maintainable code document management. 

To accomplish this, the package utilizes a multi-phase pipeline that analyzes source declarations, expresses updates as structured update plans, handles structured merges, and safely reflects validated changes back into the source code using external tools.

## Package Responsibilities

- Manage the end-to-end generation, validation, merging, rendering, and application of docstring updates to source code files.
- Provide domain-specific error handling and phase tracking for docstring update failures.
- Model lines, sections, and rendered structures of docstrings.

## Architecture

The `src/gyomu_docstring` package is structured around core docstring update operations and error handling. 

- **`src/gyomu_docstring/error`**: Defines domain-specific exception classes and phase tracking mechanisms to manage failures during the docstring update process.
- **`src/gyomu_docstring/update`**: Manages the generation, validation, merging, rendering, and application of update plans to source code files. It contains two primary sub-components:
  - **`src/gyomu_docstring/update/docstring`**: Provides data structures and models for representing lines, sections, and rendered symbols of docstrings.
  - **`src/gyomu_docstring/update/internal`**: Implements internal logic for building docstring contexts, constructing and validating update plans, creating merge plans, and rendering formatted docstrings.

The root package integrates the error handling mechanisms from `src/gyomu_docstring/error` with the planning, validation, and execution workflows located within `src/gyomu_docstring/update`.

## Design Principles

- Treat docstrings as structured artifacts corresponding to source code to enable safe reuse in downstream processing and prevent unconditional overwrites.
- Isolate docstring analysis, AI content generation, document generation, and file update processes to maintain independent responsibilities and prevent tight coupling.
- Require explicit Update Plans before applying any docstring modifications to ensure all changes are verifiable and support review workflows.
- Execute all file operations based on a normalized path model to guarantee consistent document updates across monorepo and complex project structures without environment dependencies.
- Abstract AI provider and model dependencies to prevent direct coupling and maintain architectural flexibility.

## Important Constraints

- Do not execute docstring updates without analyzing the source code.
- Do not overwrite existing docstrings unconditionally.
- Do not apply docstring changes without going through an Update Plan.
- Do not couple document generation logic with file update processing.
- Do not depend on specific directory structures or build methods.
- Do not depend directly on specific AI providers or models.

## Editing Rules

- Explicitly specify parameter and return types for public APIs and main application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and suppressions for type checking, and strictly limit their scope and reason when necessary.
- Define and validate structured data at external boundaries and persistence layers using Pydantic models.
- Use dataclasses or appropriate data structures for internal state representation.
- Do not duplicate the same concept or constraints across multiple data structures.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at appropriate boundaries instead of using them for expected failures.
- Design packages with clear responsibilities and ensure dependencies flow from higher-level workflows to lower-level functions.
- Never introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than internal implementation details.
- Use Protocol and constructor injection to declare contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and required changes rather than anticipated future abstractions.
- Implement stateless operations as pure functions whenever possible.
- Separate I/O operations involving the file system, external services, and LLMs from business logic.
- Validate AI outputs with Pydantic models before using them.
- Encapsulate AI provider-specific APIs and types behind appropriate adapters and infrastructure boundaries.
- Isolate AI execution, routing, fallback, and retry logic from callers using clean interfaces.
- Use structured data such as concepts and analysis results as inputs for document generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of directly assembling Markdown strings.
- Treat code-derived concepts and human-managed knowledge as independent sources of information.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use temporary directories and fixtures for file system tests, mocking only necessary external services.
- Align mock implementations with actual public interfaces rather than internal implementation details.
- Consolidate shared logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Follow existing naming conventions, package structures, and code styles while minimizing change scopes.
- Maintain code that passes ruff, mypy, and pytest checks.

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
