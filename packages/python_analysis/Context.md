# Gyomu Python Analysis

## Repository Overview

Gyomu Python Analysis functions as a static analysis and workspace management library designed to parse Python codebases within Gyomu. Its primary responsibility is to analyze Python projects and workspaces, extracting code structures, declarations, and dependencies into a structured analysis model. 

The package manages analysis targets and configurations consistently through Project Context and Workspace Context, handling analysis results and project states in a reusable format. By fulfilling this role, it establishes a common analysis infrastructure utilized by upper layers such as Concept, Facts, and Docstring.

## Package Responsibilities

- Analyze Python source code semantics, structures, and documentation.
- Resolve symbols, types, and code dependencies within a workspace.
- Manage project configuration, workspace structure, and file discovery.
- Track code changes and manage snapshots over time.
- Integrate linting, type-checking, and formatting utilities.

## Architecture

The package architecture is organized into three primary areas: core analysis, reference resolution, and snapshot management within `src/gyomu_python_analysis/`.

- **`src/gyomu_python_analysis/analysis`**: Coordinates core code analysis, project and workspace initialization, and module loading. It contains `src/gyomu_python_analysis/analysis/analyzers`, which provides specific modules for examining Python code elements, classes, functions, and imports. This layer includes `src/gyomu_python_analysis/analysis/analyzers/ast`, which performs AST-based expression and statement analysis and builds lookup indices. Workspace configuration management directly supports this area by providing project and workspace contexts for initialization and module loading.
- **`src/gyomu_python_analysis/resolve`**: Handles workspace-level resolution of references, symbols, classes, and types. It relies on import analysis and module symbols to resolve code references, and transforms type expressions into resolved types.
- **`src/gyomu_python_analysis/snapshot`**: Manages project snapshots, change analysis, diff computation, and workspace persistence. It creates snapshots by enumerating target files and generates file snapshots, which are subsequently compared to analyze project modifications over time.

## Design Principles

- Derive analysis results deterministically from source code and project configurations without relying on AI inference, ensuring pure structural analysis.
- Isolate analysis responsibilities from upper-layer tasks such as documentation generation, docstring management, and application-specific decision logic to prevent coupling.
- Provide analysis results as read-only structured models and snapshots to preserve source code integrity and enable safe reuse across multiple downstream processes.
- Centralize Python-specific parsing mechanics within a common infrastructure to prevent upper layers from depending directly on external parsing library implementation details.
- Manage project boundaries, source roots, and path resolution consistently across projects and workspaces using unified context structures.

## Important Constraints

- Do not rewrite source code.
- Do not generate, update, or apply documentation, including READMEs, design documents, and docstrings.
- Do not implement AI-based inference or semantic analysis.
- Do not introduce project-specific analysis logic into the common analysis infrastructure.
- Do not expose implementation details of Python analysis libraries as upper-layer public APIs.
- Do not implement application-specific decision logic using analysis results.
- Do not couple analysis processing with documentation update processing.

## Editing Rules

- Specify explicit argument and return types for public APIs and core application logic.
- Maintain type-safe implementations conforming to strict mypy settings.
- Avoid Any and suppressions for type checking; restrict their scope and rationale when necessary.
- Define and validate structured data at system boundaries using Pydantic models or equivalent explicit schemas.
- Use dataclasses or appropriate data structures for internal state representation.
- Avoid duplicating data structures or constraints representing the same concept across multiple locations.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them to communicate expected failures.
- Design packages with clear responsibilities and direct dependencies from upper workflows to lower functions.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than internal implementation details.
- Use Protocols and constructor injection to declare contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate I/O operations involving the file system, external services, or LLMs from business logic.
- Validate AI outputs with Pydantic models or schemas before use.
- Encapsulate AI-provider-specific APIs and types within adapters or infrastructure boundaries.
- Design interfaces that isolate AI execution, routing, fallback, and retry logic from callers.
- Use structured data like concepts and analysis results as inputs for document generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of directly assembling Markdown strings.
- Treat code-derived concepts and human-managed knowledge as independent information sources.
- Reference appropriate single sources of truth instead of duplicating design knowledge.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for file system tests, mocking only uncontrollable external dependencies.
- Base mocks on public interfaces rather than internal implementation details or call counts.
- Consolidate shareable logic into existing packages to prevent duplication.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Follow existing naming conventions, package structures, and code styles while minimizing change scope.
- Pass all repository inspections and tests including ruff, mypy, and pytest.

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
