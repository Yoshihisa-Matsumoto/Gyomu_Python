# Gyomu Facts

## Repository Overview

The `gyomu-facts` package provides a foundational infrastructure for structuring, retrieving, and referencing facts related to Gyomu projects and packages in a type-safe and consistent manner. Its primary responsibility is to treat package structures and configurations as shared facts, enabling upper-level processing to uniformly utilize development contexts. 

To achieve this, the package implements core fact analysis through Package Analysis and evaluates directory importance through Directory Ranking. It incorporates flexible directory selection strategies, such as top-score and importance-based options, to analyze and prioritize software package structures.

## Package Responsibilities

- Provide core fact analysis and directory ranking capabilities for package evaluation.
- Support flexible directory selection strategies using top-score and importance metrics.

## Architecture

The package is structurally organized around the `src/gyomu_facts` root directory, which houses the primary fact analysis and directory ranking capabilities. Within this structure, the `src/gyomu_facts/package` directory serves as a specialized architectural component responsible for handling package-specific fact analysis, directory ranking calculations, and selection options. 

The `PackageFacts` component located within the package area depends on directory selection options and scoring/ranking logic to execute its evaluation workflows, utilizing both top-score and importance-based strategies for directory selection.

## Design Principles

- Model project and package facts as shared, type-safe, and declarative structures to ensure uniform handling without implicit type conversions.
- Decouple fact definitions and acquisition mechanisms from upper-level analysis, preventing consumers from depending directly on retrieval details or storage implementations.
- Group related facts into type-safe collections to maintain stable consumer structures and support seamless extensions with new fact types.
- Isolate fact acquisition from state management, persistence, AI inference, and application-specific decision logic to preserve foundational purity.

## Important Constraints

- Do not allow consumers of facts to directly implement individual fact-fetching logic.
- Do not mix fact definitions with analysis and decision logic that utilize facts.
- Do not assign the responsibility of modifying source code or project configurations.
- Do not implement application-specific decision logic that utilizes facts.
- Do not incorporate AI-based analysis or inference into fact-fetching processes.
- Do not handle fact presentation or document generation.
- Do not allow consumers to directly depend on fact persistence methods or storage implementations.
- Do not directly depend on specific AI providers or models.
- Do not incorporate state management processes such as snapshots or change detection into fact-fetching processes.
- Restrict runtime dependencies to `gyomu-schema`, `gyomu-infra`, `gyomu-python-analysis`, and `returns`.
- Preserve the existing public export structure of exactly 6 exported symbols.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, limiting their scope and justification when necessary.
- Define and validate structured data at external boundaries and persistence layers using explicit schemas like Pydantic models.
- Use appropriate data structures like dataclasses for internal state representation.
- Do not duplicate the same conceptual data structures or constraints across multiple locations.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Use exceptions only for unexpected errors rather than business logic failures, and handle them appropriately at boundaries.
- Design packages with clear responsibilities and unidirectional dependencies from upper workflows to lower functions.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than their implementation details.
- Use Protocols and constructor injection to declare contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate I/O operations involving the file system, external services, and LLMs from business logic.
- Treat AI outputs as untrusted data and validate them with Pydantic models before use.
- Isolate dependencies on AI-provider-specific APIs and types within adapters and infrastructure boundaries.
- Design interfaces that decouple AI execution, routing, fallback, and retry logic from callers.
- Use structured data like concepts and analysis results as inputs for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document rather than building Markdown strings directly.
- Treat code-derived concepts and human-managed knowledge as independent information sources.
- Avoid duplicating design knowledge across multiple management locations by referencing the appropriate source.
- Update or add corresponding tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for file system and project structure tests, mocking only controlled dependencies.
- Mock dependencies based on actual public interfaces rather than internal implementation details and call counts.
- Consolidate shareable logic into existing packages without duplication.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles while keeping change scopes minimal.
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
