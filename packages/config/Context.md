# Gyomu Config

## Repository Overview

The `gyomu-config` package provides a foundational configuration management infrastructure for the Gyomu project and its applications. Its primary responsibility is to abstract access to configuration sources and destinations, preventing dependent upper-layer processes from directly coupling to specific implementations like the file system. 

The package achieves this by defining configuration requests through common models, managing multi-path merging strategies, and utilizing state-validated caching to ensure efficient access. Furthermore, it incorporates Pydantic-based model validation to deliver structured configuration handling and integrates Gyomu-specific settings into the unified management architecture.

## Package Responsibilities

- Manage the retrieval, caching, and persistence of configuration instances.
- Provide extensible request definitions and merging strategies for single and multi-path configurations.
- Handle file operations including existence checks, optional and mandatory retrieval, and saving.
- Cache configuration states using file metadata to ensure efficient retrieval.

## Architecture

The package is structured hierarchically around core configuration management, with `src/gyomu_config` serving as the primary architectural boundary. This top-level directory houses the overarching request handling, path resolution, merging strategies, file operations, and caching mechanisms managed by components like `ConfigManager`.

Beneath this core, specialized sub-packages handle distinct structural responsibilities:
- `src/gyomu_config/cache` provides caching mechanisms, utilizing cache entries, validation protocols, file states, and cache keys. Specifically, `FileCacheValidator` validates `FileState` and `FileConfigCacheKey` for `FileConfigCache`.
- `src/gyomu_config/file` manages file-based configuration operations, including saving configurations and retrieving simple, mandatory, and complex multi-path configurations.
- `src/gyomu_config/file/internal` acts as a lower-level component supporting the file subsystem by providing internal retrieval logic for fetching single configurations from resolved path requests for both optional and mandatory files.
- `src/gyomu_config/gyomu` handles the domain-specific resolution of Gyomu configuration file paths and loads specific configuration sections into validated Pydantic models, depending on path resolution and validation processes.

## Design Principles

- Strict separation of concerns between configuration consumers and concrete storage or access implementations to shield upper layers from internal changes.
- Enforcement of explicit, type-safe data models and standardized interfaces for all configuration requests and management operations.
- Encapsulation of file-based access and caching mechanisms as internal implementation details behind abstract interfaces.
- Isolation of domain-specific settings and business logic from the generalized, reusable configuration management infrastructure.

## Important Constraints

- Do not couple callers of configuration management directly with individual file access implementations.
- Do not mix the common contracts for configuration retrieval and persistence with their specific implementations.
- Do not mix configuration management responsibilities with application-specific business logic.
- Do not embed application-specific decision logic into configuration retrieval or persistence mechanisms.
- Do not make the consumers of configuration management unnecessarily dependent on concrete cache implementations.
- Do not incorporate Gyomu-specific configuration handling into the general-purpose configuration management mechanism unnecessarily.
- Do not perform source code analysis, modifications, or project structure analysis unrelated to configuration management responsibilities.
- Do not incorporate AI analysis or inference into configuration retrieval or persistence processing.
- Do not handle application-specific execution or workflow control beyond configuration retrieval and persistence.
- Do not depend directly on specific AI providers or models.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, and limit their scope and rationale when necessary.
- Define and validate structured data at system boundaries using explicit Pydantic schemas.
- Use dataclasses or appropriate data structures for internal state representation.
- Do not duplicate data structures or constraints for the same concept across multiple locations.
- Represent expected failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them to communicate expected failures.
- Design packages with clear responsibilities and ensure dependencies flow from higher-level workflows to lower-level features.
- Do not introduce circular dependencies between packages.
- Interact with other packages through public APIs rather than implementation details.
- Use Protocol and constructor injection to specify contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate I/O operations involving the file system, external services, or LLMs from business logic.
- Treat AI output as untrusted input and validate it with Pydantic models before use.
- Enclose AI-provider-specific APIs and types within adapters or infrastructure boundaries.
- Separate AI execution, routing, fallback, and retry responsibilities behind clean interfaces.
- Use structured data like Concepts and analysis results as inputs for document generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document rather than building Markdown strings directly.
- Treat code-derived Concepts and human-managed Knowledge as independent information sources.
- Add or update corresponding tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs or external services.
- Use actual temporary directories or fixtures for file system and project structure tests, mocking only external service dependencies.
- Align mock dependencies with public interfaces without over-relying on internal implementation details.
- Consolidate shareable logic into existing packages without duplication.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles while keeping changes minimal.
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
