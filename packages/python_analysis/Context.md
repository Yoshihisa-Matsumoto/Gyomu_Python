# Gyomu Python Analysis

## Repository Overview

Gyomu Python Analysis functions as a static analysis and workspace management library for Python codebases within Gyomu. Its primary responsibility is to analyze Python projects and workspaces to extract structured analysis models of source code structures, declarations, and dependencies. 

The package manages analysis targets and configurations consistently through Project Context and Workspace Context, handling analysis results and project states in a reusable format. By doing so, it establishes a common analysis infrastructure that supplies structured data to upper layers such as Concept, Facts, and Docstring, while supporting AST parsing, cross-module reference and type hierarchy resolution, modification tracking via snapshots, and integration with Mypy and Ruff.

## Package Responsibilities

- Analyze Python source code semantics, structures, and documentation.
- Resolve symbols, types, and code dependencies within a workspace.
- Manage project configuration, workspace structure, and file discovery.
- Track code changes and manage snapshots over time.
- Integrate linting, type-checking, and formatting utilities.

## Architecture

The package is structured around core analysis coordination, resolution mechanisms, and snapshot management:

- **`src/gyomu_python_analysis/analysis`**: Coordinates core code analysis, module loading, project and workspace initialization, and metadata creation. It relies on workspace configuration management to initialize contexts and load modules.
- **`src/gyomu_python_analysis/analysis/analyzers`**: Contains core analysis modules for examining Python code elements, classes, functions, variables, dependencies, docstrings, imports, types, and Pydantic models. Internal sub-modules provide shared calculation utilities.
- **`src/gyomu_python_analysis/analysis/analyzers/ast`**: Performs AST-based analysis of statements, expressions, and data structures, building structural lookup indices for classes, functions, and imports.
- **`src/gyomu_python_analysis/resolve`**: Handles reference, symbol, class, and type resolution within a workspace context, managing project membership, module analysis caches, and type serialization. It utilizes import analysis and module symbols to resolve code references.
- **`src/gyomu_python_analysis/snapshot`**: Manages project snapshots, change analysis, diff computation, workspace persistence, and snapshot validation by enumerating target files and generating file snapshots.

## Design Principles

- Ensure deterministic derivation of analysis results strictly from source code and project configurations without incorporating AI-based inference or semantic analysis.
- Maintain a strict architectural separation between analysis processes and upper-layer operations such as documentation generation, docstring management, and application-specific decision logic.
- Provide analysis results solely as read-only structured models, guaranteeing that analysis execution never modifies source code.
- Consolidate Python-specific parsing mechanisms into a shared foundational layer to prevent upper layers from depending directly on external parsing implementation details.
- Manage project boundaries, source roots, and path resolution consistently across projects and workspaces using unified context and snapshot persistence mechanisms.

## Important Constraints

- Do not rewrite source code.
- Do not generate or update documentation, including READMEs and design documents.
- Do not generate, update, or apply docstrings.
- Do not implement AI-based inference or semantic analysis.
- Do not introduce project-specific analysis logic into the common analysis infrastructure.
- Do not expose implementation details of Python analysis libraries as public APIs of upper layers.
- Do not implement application-specific decision logic using analysis results.
- Do not combine analysis processing with documentation update processing.

## Editing Rules

- Explicitly specify argument and return types for public APIs and core application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, restricting their scope and justification when necessary.
- Define and validate structured data at external boundaries using explicit Pydantic models.
- Use appropriate data structures such as dataclasses for internal state representation.
- Do not duplicate identical concept data structures or constraints across multiple locations.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Handle expected failures with Result types instead of relying heavily on exceptions, processing exceptions appropriately at boundaries.
- Design package responsibilities clearly, ensuring dependencies flow from higher-level workflows to lower-level features.
- Do not introduce circular dependencies between packages.
- Interact with other packages solely through their public APIs rather than internal implementation details.
- Leverage Protocol and constructor injection to specify contracts for external dependencies and interchangeable processing.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions wherever possible.
- Separate input/output operations involving the file system, external services, or LLMs from business logic.
- Treat AI output as untrusted input and validate it with Pydantic models before use.
- Confine dependencies on AI-provider-specific APIs and types to appropriate adapters and infrastructure boundaries.
- Design AI interfaces to separate execution, routing, fallback, and retry responsibilities from callers.
- Use structured data like concepts and analysis results as inputs for document generation.
- Treat document composition, content, translation, and rendering as independent responsibilities.
- Route document generation through structured intermediate representations like Document rather than assembling Markdown strings directly.
- Treat source-derived concepts and human-managed knowledge as independent information sources.
- Update or add corresponding tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for file system and project structure tests, mocking only necessary external services.
- Base mock dependencies on actual public interfaces without over-relying on internal implementation call counts or details.
- Consolidate shared logic into existing packages rather than duplicating implementations.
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
