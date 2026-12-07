# Gyomu Workflow

## Repository Overview

The `gyomu-workflow` package acts as the core workflow engine for the Gyomu CLI, providing an orchestration foundation that executes code analysis, concept generation, and documentation processing as a unified workflow. Its primary responsibility is to manage execution order, oversee checkpoints, and verify artifact states to enable selective execution, process resumption, and incremental updates. 

By separating individual processing implementations from overall workflow control, the package ensures reproducible and maintainable project processing. It supports this architectural role through mechanisms including checkpoint-based execution, target resolution, content generation actions, and automated project repairs.

## Package Responsibilities

- Manage the execution and validation of snapshot workflow pipelines.
- Validate and repair Python project structures and package symbols.
- Handle test helper inventories and type parameter configuration defaults.
- Coordinate user interaction prompts and configuration migrations.

## Architecture

The `src/gyomu_workflow` package is organized into core structural areas supporting workflow execution, project management, and testing utilities:

- **`src/gyomu_workflow` (Core Root):** Coordinates the overall workflow pipeline, managing user interaction prompts, configuration migration, and integrating project validation with snapshot execution.
- **`src/gyomu_workflow/snapshot`:** Implements the snapshot workflow pipeline. It handles request validation, target resolution, and checkpoint management to execute specific actions such as processing docstrings, packages, directories, READMEs, and LLM contexts.
- **`src/gyomu_workflow/project`:** Handles Python project structure validation, error definition, and automated structural repairs for missing files and symbols, relying on validation error and file creation processes.
- **`src/gyomu_workflow/test` and `src/gyomu_workflow/test/helpers/_internal`:** Provide the testing suite architecture, including test helper update utilities, default settings migration, inventory reconciliation, and helper file validation, where type parameter configurations manage default workspace and model project settings.

## Design Principles

- Strict separation of concerns where workflows manage processing order and execution conditions, delegating domain logic, snapshots, and change detection to specialized external packages via defined interfaces.
- Complete decoupling of execution environments, ensuring workflows remain entirely independent of specific usage forms like CLI, MCP, or Agent implementations, as well as AI provider details.
- Modular step architecture treating individual workflow steps as independent actions, enforcing strict isolation without shared internal implementation details or hidden states.
- Independent state tracking where checkpoints are treated strictly as historical records of successful step completion rather than indicators of current artifact existence, triggering re-execution when artifacts are missing despite valid checkpoints.
- Fail-fast execution model that explicitly handles step successes and failures, halting subsequent processing immediately upon failure and returning clear error results to the caller.

## Important Constraints

- Do not implement domain logic for individual processes within the workflow.
- Do not implement Directory Concept, Package Concept, or README generation processing; delegate these to their respective responsible packages.
- Do not implement snapshot generation, persistence, or change detection logic.
- Do not treat checkpoints as the state of generated artifacts; treat them strictly as execution completion history.
- Do not depend on specific execution environments such as CLI, MCP, or Agents.
- Do not depend directly on AI provider or LLM implementations from within the workflow.
- Do not depend on the internal implementation details of lower-level packages; coordinate processing exclusively through public interfaces.
- Do not share unnecessary state or implementation details between workflow steps.
- Do not execute subsequent steps when a step fails; explicitly return the failure result to the caller.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, limiting their scope and justification when necessary.
- Use Pydantic models to define and validate structured data at boundaries like JSON, YAML, and persistence.
- Use dataclasses or appropriate data structures for internal state representation.
- Do not duplicate data structures or constraints for the same concept across multiple locations.
- Represent expected application failures explicitly using returns.Result, Success, and Failure.
- Handle exceptions at boundaries rather than using them to communicate expected failures.
- Design package dependencies to flow from higher-level workflows to lower-level features without circular dependencies.
- Rely only on public APIs of other packages rather than internal implementation details.
- Use Protocols and constructor injection to define contracts for external dependencies and interchangeable logic.
- Base designs on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free logic as pure functions whenever possible.
- Separate I/O with the file system, external services, and LLMs from business logic.
- Validate AI outputs with Pydantic models before use.
- Encapsulate AI provider-specific APIs and types behind adapters and infrastructure boundaries.
- Isolate AI execution, routing, fallback, and retry logic behind clean interfaces.
- Use structured data like Concepts as inputs for document generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of building Markdown strings directly.
- Treat code-derived Concepts and human-managed Knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use temporary directories and fixtures for file system tests while mocking external services.
- Match mock implementations to actual public interfaces without depending excessively on internal details.
- Consolidate shared logic into existing packages without duplication.
- Evaluate standard libraries and existing dependencies before adding new packages.
- Follow existing naming conventions, package structures, and code styles while minimizing change scopes.
- Ensure code passes ruff, mypy, and pytest checks.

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
