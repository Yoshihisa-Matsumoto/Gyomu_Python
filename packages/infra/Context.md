# Gyomu Infra

## Repository Overview

`gyomu-infra` serves as the core infrastructure and utility package for the Gyomu ecosystem. Its primary responsibility is to provide foundational services and handle concrete interactions with the application's external environment, such as file operations, configuration loading, CSV processing, archives, and database access. 

By centralizing processes that depend on external libraries and execution environments, the package abstracts away infrastructure implementation details. This architectural separation prevents upper-level packages from depending directly on low-level infrastructure concerns, ensuring a decoupled system design.

## Package Responsibilities

- Provide foundational infrastructure and utility modules supporting the Gyomu ecosystem.
- Manage structured data exchange through file serialization, CSV processing, and database persistence.
- Execute system-level operations such as subprocesses, file searching, and archive handling.
- Expose domain-specific infrastructure services including business calendars, parameter access, and variable translation.

## Architecture

The package is structurally organized into distinct infrastructural domains under `src/gyomu_infra/`:

* **`src/gyomu_infra/csv`**: Manages CSV operations, handling reading, writing, and configuration. It integrates with Pydantic models for data validation and relies on internal CSV options for configuration.
* **`src/gyomu_infra/filesystem`**: Provides foundational file I/O, manipulation, search, and access-checking utilities to support file and directory management.
* **`src/gyomu_infra/stream`**: Handles stream processing and I/O utilities, featuring lazy single-use streams of Result values via `RecordStream` and byte stream file-writing functions.
* **`src/gyomu_infra/process`**: Encapsulates subprocess execution, managing background processes, execution results, and error handling through dedicated models and exceptions.
* **`src/gyomu_infra/db/repository`**: Defines database management and querying architecture, containing abstract repository interfaces implemented via SQLAlchemy (such as `SqlAlchemyMarketHolidayRepository` and `SqlAlchemyParameterMasterRepository`).

## Design Principles

- Centralize input/output and side-effect processing into shared infrastructure functions to prevent upper layers from depending directly on execution environment details.
- Isolate specific external library APIs and database implementation details behind internal interfaces and distinct architectural boundaries, such as Repositories and Mappers.
- Enforce strict separation of concerns among distinct technical domains including the file system, databases, configuration management, and data transformation.
- Validate all external data at system boundaries using schemas before treating it as internal application models to prevent invalid data propagation.
- Standardize error handling by translating implementation-specific failures into a unified error model that retains traceability information.
- Prohibit the inclusion of application-specific business logic, domain knowledge, or product-specific dependencies within the infrastructure layer.

## Important Constraints

- Do not implement business logic.
- Do not depend on application-specific domain logic.
- Do not expose external library-specific types or APIs through the public interface.
- Do not leak infrastructure implementation details to upper application layers.
- Do not treat external data as internal application models without validation.
- Do not implement business processing dependent on specific database products or external services.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain a type-safe implementation that conforms to strict mypy settings.
- Avoid Any and type-checking suppressions, and limit their scope and justification when necessary.
- Define and validate external boundary data and persistent structures using explicit Pydantic models.
- Use appropriate data structures such as dataclasses for internal state representation.
- Do not duplicate data structures or constraints for the same concept across multiple places.
- Express expected failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them to communicate expected failures.
- Design packages with clear responsibilities and ensure dependencies flow from higher-level workflows to lower-level functions.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages rather than their implementation details.
- Use Protocol and constructor injection to specify contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate input/output operations involving the file system, external services, and LLMs from business logic.
- Treat AI outputs as untrusted data and validate them with Pydantic models before use.
- Confine dependencies on AI-provider-specific APIs and types to adapters or infrastructure boundaries.
- Design AI interfaces that separate execution, routing, fallback, and retry from callers.
- Use structured data like concepts and analysis results as inputs for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document rather than building Markdown strings directly.
- Treat source-code-derived concepts and human-managed knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for file system and project structure tests while mocking controlled dependencies.
- Align mock dependencies with public interfaces without over-relying on internal call counts or details.
- Consolidate shared logic into existing packages without duplicating implementations.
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
