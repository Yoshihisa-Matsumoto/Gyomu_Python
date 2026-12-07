# Gyomu Concept

## Repository Overview

`gyomu-concept` is a core project documentation and concept management package within Gyomu. Its primary responsibility is to build structured project models known as `Concept`s, which combine source code analysis with human-managed knowledge to serve as a shared knowledge representation for humans and AI. The package is responsible for constructing Directory and Package Concepts and utilizing this structured knowledge to execute document building workflows, manage section builders, and render multi-language project documentation, including README files and LLM context documents.

## Package Responsibilities

- Manage document generation workflows, context initialization, and markdown rendering.
- Build and maintain directory and package concept records within project storage.
- Construct structured README and LLM context documentation sections.
- Analyze package metadata and dependencies to support documentation generation.

## Architecture

The package architecture is organized around core conceptual domains located within `src/gyomu_concept/`:

- **Document Generation (`src/gyomu_concept/document`)**: Manages document definitions, output configurations, and rendering workflows. It initializes base contexts—loading package knowledge files—and utilizes project contexts and output configurations to produce text and binary rendered documents while resolving output paths.
- **LLM Context Building (`src/gyomu_concept/llm_context/builder/section`)**: Supplies section builders and configurations dedicated to specific documentation areas, such as architecture, design principles, editing rules, constraints, navigation, overview, and package responsibilities.
- **README Construction (`src/gyomu_concept/readme/builder/section`)**: Contains section builders responsible for generating individual segments of a README document, covering architecture, dependencies, development, installation, license, overview, and public API.
- **Directory Management (`src/gyomu_concept/directory/internal`)**: Handles internal implementations for building, processing, loading, saving, and managing directory concepts and file summary records. It relies on path resolution and file summary records, persisting built concepts to project storage via save operations.
- **Package Operations (`src/gyomu_concept/package/internal`)**: Provides internal mechanisms for handling package concepts through coordinated dependency collection, path resolution, loading, saving, and processing operations.

## Design Principles

- Treat Concepts as structured knowledge models representing project structures and responsibilities, combining source code analysis and human-managed knowledge to ensure design intent is preserved across multiple reuse scenarios.
- Maintain strict architectural separation between Concepts, source code analysis, and document generation, prohibiting rendering logic from leaking into core models or output constraints from affecting Concept structures.
- Isolate AI execution dependencies by routing all AI-driven processing exclusively through gyomu-ai-compiler, preventing direct coupling to specific AI providers, SDKs, or models while keeping document-specific translation definitions within the Concept layer.
- Manage different granularity levels, such as Packages and Directories, according to their respective responsibilities to accurately reflect varying structural layers without editor or IDE dependencies.

## Important Constraints

- Do not tightly couple Concept generation with Markdown rendering.
- Do not expose public APIs that depend directly on specific AI models or Providers.
- Do not depend on editor- or IDE-specific features.
- Do not mix source code analysis logic into document generation processing.
- Do not introduce output-format constraints (such as Markdown) into Concepts themselves.
- Do not introduce AI Provider-specific SDKs or implementation details.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, limiting their scope and justification when necessary.
- Define and validate JSON, YAML, persisted data, and external structured data using Pydantic models.
- Use appropriate data structures like dataclasses for internal state representation.
- Do not define the same data structure or constraint in multiple places.
- Represent expected application failures explicitly using returns.Result, Success, and Failure.
- Use exceptions sparingly for expected failures, and handle them appropriately at system boundaries.
- Design packages with clear responsibilities and direct dependencies from upper workflows to lower functions.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than implementation details.
- Use Protocol and constructor injection to declare contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement stateless logic as pure functions whenever possible.
- Separate input/output operations involving the filesystem, external services, and LLMs from business logic.
- Validate AI outputs with Pydantic models before use.
- Encapsulate AI provider-specific APIs and types behind adapters and infrastructure boundaries.
- Design interfaces that abstract AI execution, routing, fallback, and retry logic from callers.
- Use structured data like concepts and analysis results as inputs for documentation generation.
- Treat document composition, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of directly assembling Markdown strings.
- Treat concepts derived from source code and human-managed knowledge as independent information sources.
- Add or update corresponding tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs and external services.
- Use temporary directories and fixtures for filesystem and project structure tests, mocking only external service dependencies.
- Mock dependencies based on public interfaces rather than internal implementation details or call counts.
- Consolidate shareable logic into existing packages without duplication.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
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
