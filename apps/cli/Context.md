# Gyomu CLI

## Repository Overview

The `gyomu-cli` package serves as the primary command-line interface for the Gyomu ecosystem, functioning as an execution interface that bridges user inputs and core application logic. It is responsible for receiving commands, arguments, and options, constructing the necessary input data, and invoking application features such as workflows. 

By separating command-line input processing from the underlying application logic, the package ensures that Gyomu's capabilities are accessible through a consistent interface. It utilizes Typer to expose core commands for user interaction, configuration, and execution tasks.

## Package Responsibilities

- Expose a command-line interface for interacting with the Gyomu ecosystem.
- Orchestrate core user workflows including code snapshot execution and test runners.
- Configure environment and AI settings for underlying services.

## Architecture

The package is structurally organized around a single core command-line interface application located at `src/gyomu_cli`. 

The `src/gyomu_cli` directory serves as the primary architectural area, responsible for defining command entry points and registering configuration settings. Its key operational boundaries include handling user greetings, configuring Google routing and AI settings, executing package code snapshots, and running tests. 

Within this structure, the main CLI application directly invokes snapshot requests for projects.

## Design Principles

- Strict Separation of Concerns: The CLI layer is strictly limited to handling command-line input, parsing arguments, constructing execution requests, and presenting results, while delegating all application processing, domain logic, and workflow control to lower-level packages via public interfaces.
- Input Boundary Validation: All input values are validated and transformed into type-safe execution requests at the CLI boundary, ensuring downstream components receive reliable data without carrying CLI-specific concerns.
- Explicit Configuration and Dependency Management: Execution targets and options are handled explicitly through a Composition Root pattern using dependency injection, avoiding implicit configurations, unpredictable behaviors, and direct dependencies on internal implementation details.
- Interface-Driven Architecture: Core functionalities such as workflow orchestration, AI model routing, and retry logic are decoupled from the CLI to maintain independent, reusable application logic that can support alternative execution interfaces in the future.
- Precise Error and Status Handling: Execution results and errors are strictly distinguished to provide clear user feedback and appropriate termination statuses, facilitating reliable integration with shell scripts and automation pipelines.

## Important Constraints

- Do not implement domain logic for individual features within the CLI package.
- Do not implement Python source code analysis, snapshot generation/comparison, or documentation generation/update logic directly in the CLI.
- Do not implement Directory Concept, Package Concept, README, or LLM Context generation logic.
- Do not duplicate workflow execution order, checkpoint, or resumption control logic.
- Do not call AI providers or LLM APIs directly from the CLI.
- Do not depend on internal implementations of lower-level packages; invoke processing exclusively through public interfaces.
- Do not delegate CLI-specific argument parsing or display formatting to lower-level packages.
- Do not manage CLI execution state with a custom persistence mechanism unless strictly necessary.
- Do not introduce unnecessary dependencies on specific shells, terminals, or IDE environments.
- Ensure command execution results and errors are explicitly handled so success and failure can be determined by callers.

## Editing Rules

- Explicitly type parameters and return values for public APIs and primary application logic.
- Maintain strict mypy-compliant type safety and avoid unnecessary Any or type-checking suppressions.
- Define and validate JSON, YAML, persisted, and boundary-crossing structured data using Pydantic models.
- Use appropriate data structures such as dataclasses for internal states to avoid unnecessary validation overhead.
- Do not duplicate data structures or constraints across multiple locations.
- Represent expected application failures explicitly using returns.Result, Success, and Failure.
- Keep side effects isolated and implement side-effect-free logic as pure functions.
- Separate I/O operations involving the file system, external services, and LLMs from business logic.
- Treat AI outputs as untrusted input and validate them with Pydantic models before use.
- Isolate AI provider-specific APIs and types behind adapters and infrastructure boundaries.
- Use structured intermediate representations like Document models instead of directly generating raw Markdown strings.
- Update tests whenever observable behavior changes.
- Keep unit tests deterministic by isolating LLM and external service dependencies.
- Use actual temporary directories and fixtures for file system tests while mocking only necessary external dependencies.
- Rely on public interfaces when mocking dependencies rather than coupling tests to internal implementation details.
- Follow existing naming conventions, package structures, and code styles while keeping change scopes minimal.
- Pass all repository checks and tests including ruff, mypy, and pytest.
- Do not introduce circular dependencies between packages.
- Do not depend directly on internal implementations of other packages.
- Do not introduce unnecessary abstractions or over-engineering for hypothetical future requirements.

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
