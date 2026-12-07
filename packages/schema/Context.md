# Gyomu Schema

## Repository Overview

The `gyomu-schema` package acts as the foundational data contract layer for the Gyomu ecosystem. Its primary responsibility is to provide canonical schemas, type definitions, error hierarchies, protocols, and generic utilities that are shared across all Gyomu functional packages—including Python Analysis, Concept, Document, Knowledge, and Snapshot. 

By defining these structured representations using Pydantic, the package ensures type safety and data consistency across system boundaries while maintaining loose coupling between dependent packages.

## Package Responsibilities

- Define canonical data schemas and validation models for Gyomu packages and tools.
- Model Python source code structures, expressions, statements, and type analysis for AST processing.
- Represent structured document elements, sections, and translation instructions.
- Establish consistent application-level error definitions, recovery strategies, and domain classifications.

## Architecture

The package architecture is organized under the root namespace `src/gyomu_schema`, separating structural models and error handling into distinct domains:

- **`src/gyomu_schema/schemas/document`**: Defines core data schemas, logical sections, content elements, translation instructions, and validation rules for structured documents. Document sections directly contain structured document content elements and translation instructions.
- **`src/gyomu_schema/schemas/python`** (including **`src/gyomu_schema/schemas/python/type`**): Defines schema models and representations for Python AST analysis, covering expressions, statements, types, and type structures.
- **`src/gyomu_schema/schemas/knowledge`**: Defines schemas for structuring various knowledge domains, including coding guidelines, development operational knowledge, package usage and terminology, project roadmaps, and technical integration references.
- **`src/gyomu_schema/error`**: Establishes the application's error handling architecture. It provides a base error foundation from which application-level errors and domain-specific classifications—such as AI, configuration, database, IO, timeout, translation, and validation errors—inherit or relate, incorporating associated error resolutions and retry strategies.

## Design Principles

- Enforce a centralized data contract model by defining shared data structures and boundary schemas as Pydantic models, utilizing rich annotations for runtime validation, documentation, and AI code generation.
- Maintain strict architectural independence by prohibiting dependencies on other Gyomu packages, infrastructure concerns, or external libraries beyond Pydantic, Returns, and the Python standard library.
- Model domain semantics explicitly using distinct types for identifiers, paths, and value objects to prevent data interchange errors at compile time.
- Decouple interface contracts from concrete implementations using Protocols to control dependency directions and prevent excessive centralization of package responsibilities.
- Preserve generic utility boundaries by excluding specific business logic, application use cases, and LLM execution processes from the shared core.

## Important Constraints

- Do not depend on external libraries other than Pydantic, Returns, and the Python standard library.
- Do not depend on other packages under `gyomu`.
- Do not implement Gyomu-specific business logic.
- Do not place application- or package-specific processing within this package.
- Do not provide infrastructure-specific implementations.
- Do not implement AI model execution or LLM-specific processing.

## Editing Rules

- Explicitly type arguments and return values for public APIs and primary application logic.
- Maintain type-safe implementations that comply with strict mypy settings.
- Avoid Any and type-checking suppressions, limiting their scope and justification when necessary.
- Use explicit schemas like Pydantic models to define and validate structured data at external boundaries.
- Use appropriate data structures like dataclasses for internal state representation.
- Do not duplicate data structures or constraints for the same concept across multiple places.
- Represent expected failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions appropriately at boundaries rather than using them to communicate expected failures.
- Design package dependencies to flow from higher-level workflows to lower-level features.
- Do not introduce circular dependencies between packages.
- Interact with other packages through their public APIs rather than internal implementation details.
- Use Protocols and constructor injection to specify contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate input and output operations involving files, external services, and LLMs from business logic.
- Validate AI outputs with Pydantic models or similar schemas before use.
- Enclose dependencies on AI provider-specific APIs and types within adapters or infrastructure boundaries.
- Design interfaces that hide AI execution details such as routing, fallback, and retry from callers.
- Use structured data like Concepts and analysis results as inputs for document generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of building Markdown strings directly.
- Treat source-code-derived Concepts and human-managed Knowledge as independent sources of information.
- Reference appropriate single sources of truth instead of duplicating design knowledge.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating LLMs and external services.
- Use temporary directories or fixtures for filesystem tests, mocking only controlled external dependencies.
- Match mocks to actual public interfaces rather than depending heavily on internal call counts.
- Consolidate shared logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Follow existing naming conventions, package structures, and code styles while keeping change scopes minimal.
- Maintain a state that passes repository checks and tests using ruff, mypy, and pytest.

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
