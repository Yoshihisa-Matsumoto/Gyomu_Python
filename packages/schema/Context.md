# Gyomu Schema

## Repository Overview

The `gyomu-schema` package acts as the foundational data contract provider for the Gyomu ecosystem. Its primary responsibility is to supply canonical data schemas, validation models, type definitions, error hierarchies, protocols, and generic utilities across the project. 

By defining standardized data representations for Python AST analysis, structured document elements, and knowledge management domains using Pydantic, the package ensures type safety and data consistency. This enables seamless data exchange between Gyomu features—such as Python Analysis, Concept, Document, Knowledge, and Snapshot—while maintaining loose coupling among dependent packages.

## Package Responsibilities

- Define canonical data schemas and validation models for Gyomu packages and tools.
- Model Python source code structures, expressions, statements, and type analysis for AST processing.
- Represent structured document elements, sections, and translation instructions.
- Establish consistent application-level error definitions, recovery strategies, and domain classifications.

## Architecture

The package is structurally organized under `src/gyomu_schema` into three primary architectural domains: schemas, error handling, and knowledge representation.

- **`src/gyomu_schema/schemas/document`**: Defines core data schemas for structured documents, logical sections, and content elements. Document sections contain these elements alongside translation instructions, strategies, states, and validation rules.
- **`src/gyomu_schema/schemas/python`** (including **`src/gyomu_schema/schemas/python/type`**): Defines schema models and representations for Python AST analysis, covering expressions, statements, types, and type structures.
- **`src/gyomu_schema/schemas/knowledge`**: Groups schemas for structuring various knowledge domains, such as coding guidelines, development operational knowledge, package metadata and usage, project roadmaps, and technical integration references.
- **`src/gyomu_schema/error`**: Implements the error handling architecture, providing a base error foundation alongside domain-specific error classifications (AI, configuration, database, IO, timeout, translation, and validation errors) that inherit from or relate to the base error infrastructure.

## Design Principles

- Centralize shared data contracts for multiple packages to maintain consistent inter-package data exchange, while keeping internal-only data structures unexposed.
- Enforce strict external dependency boundaries by restricting dependencies to Pydantic, Returns, and the Python standard library, preventing reliance on other Gyomu packages, infrastructure details, or LLM processing.
- Utilize Pydantic Schemas for external boundaries to ensure consistent validation and serialization, and mandate comprehensive annotations to support runtime validation, AI code generation, documentation, and knowledge generation.
- Encode semantic meaning into types—such as IDs and paths—to prevent parameter and value mixing, and design APIs to be immutable and declarative.
- Separate interface contracts via Protocols from concrete implementations to control dependency directions, preventing excessive aggregation in common packages and minimizing inter-package coupling.

## Important Constraints

- Do not depend on external libraries other than Pydantic, Returns, and the Python standard library.
- Do not depend on other packages under `gyomu`.
- Do not implement Gyomu-specific business logic.
- Do not place processing specific to particular applications or packages.
- Do not provide infrastructure-specific implementations.
- Do not implement AI model execution or LLM-specific processing.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations conforming to strict mypy settings.
- Avoid Any and type-checking suppression, and limit their scope and rationale when necessary.
- Define and validate structured data at system boundaries using Pydantic models.
- Use dataclasses or appropriate data structures for internal state representation.
- Avoid duplicating concept data structures or constraints across multiple locations.
- Express expected failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them to communicate expected business failures.
- Design dependencies to flow from higher-level workflows to lower-level features without circular dependencies.
- Depend only on public APIs of other packages.
- Use Protocol and constructor injection to define contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement operations without side effects as pure functions where possible.
- Separate I/O with filesystems, external services, and LLMs from business logic.
- Treat AI output as untrusted and validate it with Pydantic models before use.
- Enclose AI provider-specific APIs and types within appropriate adapters or infrastructure boundaries.
- Design interfaces that isolate AI execution, routing, fallback, and retry from callers.
- Use structured data such as concepts and analysis results as input for documentation generation.
- Treat document composition, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of building Markdown strings directly.
- Treat source-code-derived concepts and human-managed knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for filesystem and project structure tests, mocking only necessary external dependencies.
- Match mock dependencies to actual public interfaces without over-relying on internal call details.
- Consolidate shared logic into existing appropriate packages without duplication.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Follow existing naming conventions, package structures, and code styles while keeping changes minimal.
- Pass all defined ruff, mypy, and pytest checks.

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
