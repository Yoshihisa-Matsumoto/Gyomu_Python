# Gyomu Infra

## Repository Overview

`gyomu-infra` serves as the core infrastructure and utility package for the Gyomu ecosystem, providing foundational services for interacting with the external environment. Its primary responsibility is to centralize processing dependent on external libraries and execution environments—such as file operations, configuration loading, CSV and archive handling, subprocess execution, and relational database management via SQLAlchemy. By encapsulating these operations alongside domain-specific services like business calendars and parameter management, the package decouples upper-level packages from infrastructure implementation details.

## Package Responsibilities

- Provide foundational infrastructure and utility modules supporting the Gyomu ecosystem.
- Manage structured data exchange through file serialization, CSV processing, and database persistence.
- Execute system-level operations such as subprocesses, file searching, and archive handling.
- Expose domain-specific infrastructure services including business calendars, parameter access, and variable translation.

## Architecture

The package is structured into distinct infrastructure and domain-specific directories under `src/gyomu_infra/`:

- **`src/gyomu_infra/csv`**: Handles CSV parsing, reading, writing, and serialization with Pydantic model integration. CSV reading and writing operations depend directly on configuration options provided within this module.
- **`src/gyomu_infra/filesystem`**: Manages filesystem interactions, providing file I/O, file search, and file manipulation helpers. File operations utilize its utilities for access checking and state management, while file search relies on its internal enumeration and filtering capabilities.
- **`src/gyomu_infra/stream`**: Supplies stream processing and I/O utilities, featuring lazy single-use streams of `Result` values processed via `RecordStream` and byte stream file writing via `stream_to_file`.
- **`src/gyomu_infra/process`**: Implements subprocess execution capabilities, producing execution results and process handles while managing and raising dedicated subprocess errors on failure.
- **`src/gyomu_infra/gyomu/variable`**: Provides variable translation mechanics. `VariableTranslatorImpl` utilizes defined variable types and date parameter keywords to resolve placeholders.

## Design Principles

- Centralize input/output and side-effect processing into common infrastructure features to prevent upper packages from depending directly on external library or execution environment details.
- Isolate concrete external library APIs and database persistence implementation details behind standardized interfaces and separation patterns (such as Repository and Mapper) to decouple the application layer from infrastructure specifics.
- Strictly separate responsibilities across disparate concerns—such as file systems, databases, configurations, and data transformations—while prohibiting application-specific business logic and domain knowledge within the infrastructure layer.
- Enforce boundary validation using schemas for all externally acquired data to ensure invalid or unexpected data never infiltrates internal application models.
- Standardize error handling by translating errors into a common model that preserves tracing information regarding the point of failure and operation content for consistent error management across disparate infrastructure implementations.

## Important Constraints

- Do not implement business logic.
- Do not depend on application-specific domain logic.
- Do not expose external library-specific types or APIs as part of the public common interfaces.
- Do not leak infrastructure implementation details into upper application layers.
- Do not treat external data as internal application models without validation.
- Do not implement business processing that depends on specific database products or external services.

## Editing Rules

- Specify explicit parameter and return types for public APIs and core application logic.
- Maintain type-safe implementations conforming to strict mypy settings.
- Limit Any and type-checking suppressions to strictly necessary scopes with documented reasons.
- Define and validate structured data at system boundaries using Pydantic models.
- Use dataclasses for internal state representation.
- Avoid duplicating data structures or constraints across multiple locations.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them for normal control flow.
- Design packages with clear responsibilities and unidirectional dependencies from workflows to features.
- Do not introduce circular dependencies between packages.
- Interact with other packages exclusively through their public APIs.
- Use Protocols and constructor injection for external dependencies and interchangeable contracts.
- Design based on current requirements rather than speculative future abstractions.
- Implement stateless operations as pure functions.
- Isolate side-effects such as file system, external services, and LLM interactions from business logic.
- Validate AI outputs using Pydantic models before use.
- Encapsulate AI-provider-specific APIs and types behind adapter and infrastructure boundaries.
- Separate AI execution, routing, fallback, and retry logic behind clean interfaces.
- Use structured data such as concepts and analysis results as inputs for document generation.
- Treat document composition, content, translation, and rendering as independent responsibilities.
- Generate Markdown via structured intermediate representations rather than direct string concatenation.
- Treat code-derived concepts and human-managed knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating LLM and external service dependencies.
- Use temporary directories or fixtures for file system tests while mocking external services.
- Base mocks on public interfaces rather than internal implementation details.
- Consolidate shareable logic into existing packages without duplication.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Follow existing naming conventions, package structures, and code styles.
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
