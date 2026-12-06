# Gyomu Concept

## Repository Overview

`gyomu-concept` is a core project documentation and concept management package within Gyomu. Its primary responsibility is to construct structured project models known as Concepts—which combine source code analysis with human-managed knowledge to serve as a shared knowledge representation for humans and AI. The package is responsible for building Directory Concepts and Package Concepts, and utilizing these concepts along with managed knowledge to automatically generate structured README files and LLM context documentation, including multi-language project documentation renderings via robust document building workflows, section builders, and data models.

## Package Responsibilities

- Manage document generation workflows, context initialization, and markdown rendering.
- Build and maintain directory and package concept records within project storage.
- Construct structured README and LLM context documentation sections.
- Analyze package metadata and dependencies to support documentation generation.

## Architecture

The package is organized around several core functional areas rooted under `src/gyomu_concept`:

- **Document Generation (`src/gyomu_concept/document`)**: Manages document generation, definitions, and rendering workflows. It initializes document base contexts by loading knowledge files, defines document structures and output configurations, and resolves output file paths using project contexts and document definitions.
- **Documentation Builders (`src/gyomu_concept/readme/builder/section` and `src/gyomu_concept/llm_context/builder/section`)**: Provide section builders and configurations for constructing specific parts of README documents (architecture, dependencies, development, installation, license, overview, and public API) and LLM context documentation (architecture, design principles, editing rules, important constraints, navigation, overview, and package responsibilities).
- **Core Concepts and Storage (`src/gyomu_concept/directory/internal` and `src/gyomu_concept/package/internal`)**: Provide internal implementation modules for managing directory and package concepts. The directory module builds directory concepts asynchronously using path resolution and file summary records, while the package module handles dependency collection, path resolution, and internal loading, saving, and processing operations for package concepts.

## Design Principles

- Treat Concepts as structured knowledge models representing project structure and responsibilities, combining source code analysis and human-managed knowledge to reflect design intent without tying to specific output formats.
- Maintain strict separation of concerns among source code analysis, Concept construction, and document generation, ensuring pipeline components remain independent and reusable across multiple outputs.
- Abstract all AI execution through gyomu-ai-compiler to prevent direct dependencies on specific AI providers, models, or SDKs, while keeping document-specific definitions within the Concept layer.
- Manage different granularities of Concepts, such as packages and directories, according to their respective responsibilities to accurately capture multi-level project structures.

## Important Constraints

- Do not tightly couple Concept generation with Markdown rendering.
- Do not expose APIs that depend directly on specific AI models or providers.
- Do not depend on editor-specific or IDE-specific features.
- Do not mix source code analysis logic into document generation processing.
- Do not introduce Markdown or other output format constraints into the Concept model itself.
- Do not introduce AI provider-specific SDKs or implementation details.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, limiting their scope and justification when necessary.
- Define and validate structured data at external boundaries using explicit schemas like Pydantic models.
- Use appropriate data structures such as dataclasses for internal state representations.
- Avoid duplicating data structures or constraints representing the same concept in multiple places.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at appropriate boundaries rather than using them to communicate expected failures.
- Design packages with clear responsibilities, directing dependencies from upper workflows to lower functions.
- Do not introduce circular dependencies between packages.
- Interact with other packages exclusively through their public APIs rather than implementation details.
- Use Protocols and constructor injection to declare contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than anticipating future use cases with extra abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate I/O operations involving the filesystem, external services, or LLMs from business logic.
- Treat AI outputs as untrusted input and validate them with Pydantic models before use.
- Enclose dependencies on AI provider-specific APIs and types within adapters or infrastructure boundaries.
- Design interfaces that separate AI execution, routing, fallback, and retry from the caller's responsibilities.
- Use structured data like concepts and analysis results as inputs for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations such as Document rather than assembling raw Markdown strings directly.
- Treat code-derived concepts and human-managed knowledge as independent information sources.
- Reference appropriate authoritative sources instead of duplicating design knowledge across multiple places.
- Update or add corresponding tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for filesystem and project structure tests, mocking only external service dependencies.
- Align mock dependencies with actual public interfaces rather than relying excessively on internal call counts or details.
- Consolidate shareable logic into existing appropriate packages instead of duplicating it.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles while keeping change scopes minimal.
- Maintain a state that passes repository-defined inspections and tests such as ruff, mypy, and pytest.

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
