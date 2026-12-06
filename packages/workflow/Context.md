# Gyomu Workflow

## Repository Overview

The `gyomu-workflow` package functions as the core workflow engine for the Gyomu CLI, providing an orchestration foundation to execute code analysis, concept generation, and documentation processing as a consistent workflow. Its primary responsibility is to manage execution order, oversee checkpoints and artifact states, and conditionally execute necessary steps to enable process resumption and incremental updates. 

By decoupling individual task implementations from overall workflow control, the package ensures reproducible and maintainable project processing. It incorporates mechanisms for checkpoint-based execution, target resolution, content generation actions, and automated project repairs to govern snapshot generation pipelines, project structure validation, and test helper management.

## Package Responsibilities

- Manage the execution and validation of snapshot workflow pipelines.
- Validate and repair Python project structures and package symbols.
- Handle test helper inventories and type parameter configuration defaults.
- Coordinate user interaction prompts and configuration migrations.

## Architecture

The package is structurally organized around the core root `src/gyomu_workflow`, which coordinates the overall workflow pipeline, user interaction prompts, and configuration utilities. 

Within this core, three primary architectural areas define the package's subsystems:
- **`src/gyomu_workflow/snapshot`**: Implements the snapshot workflow pipeline. It manages request validation, configuration normalization, target file resolution, checkpoint loading and validation, and the execution of specific snapshot actions (such as docstrings, packages, and LLM contexts).
- **`src/gyomu_workflow/project`**: Handles Python project and package structure validation, defines validation exception and error types, and executes automated structural repairs for missing files and symbols using file creation utilities.
- **`src/gyomu_workflow/test`** and its internal helper directory (`src/gyomu_workflow/test/helpers/_internal`): Provide testing utilities, manage test helper inventories, migrate default settings, reconcile inventory items, and validate helper files. Type parameter configurations within the internal helpers manage default settings across workspaces and model projects.

## Design Principles

- Strict separation of concerns by delegating domain logic, snapshots, and change detection to specialized packages rather than implementing them within the workflow.
- Decoupling checkpoints from current artifact existence, treating them strictly as historical execution records to allow safe re-execution when artifacts are missing.
- Encapsulating individual workflow steps as independent actions to maintain a clear boundary between orchestration and task implementation.
- Enforcing execution safety and predictability by managing success and failure explicitly and halting subsequent steps upon any failure.
- Maintaining environmental independence by avoiding direct dependencies on specific execution interfaces like CLI or MCP, or lower-level implementations such as LLM providers.

## Important Constraints

- Do not implement domain logic for individual processes within this package.
- Do not implement Directory Concept, Package Concept, or README generation logic directly; delegate them to responsible packages.
- Do not implement Snapshot generation, persistence, or Change Detection logic.
- Do not treat Checkpoints as the current state of generated artifacts; treat them as histories of completed processing.
- Do not depend on specific execution environments such as CLI, MCP, or Agent.
- Do not depend directly on AI providers or LLM implementations from the workflow.
- Do not depend on internal implementations of lower-level packages; coordinate processing solely through published interfaces.
- Do not share unnecessary state or implementation details between workflow steps.
- Do not execute subsequent steps when a step fails; explicitly return the failure result to the caller.

## Editing Rules

- Explicitly specify argument and return types for public APIs and primary application logic.
- Maintain type-safe implementations compatible with strict mypy settings.
- Avoid Any and type-checking suppression, limiting their scope and justification when strictly necessary.
- Define and validate structured data at system boundaries using Pydantic models or equivalent explicit schemas.
- Use dataclasses or appropriate data structures for internal state representation, separating them from external validation models.
- Do not duplicate data structures or constraints for the same concept across multiple places.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Avoid using exceptions for expected failures, and handle exceptions appropriately at boundaries.
- Design packages with clear responsibilities and direct dependencies from upper workflows to lower functions.
- Do not introduce circular dependencies between packages.
- Depend only on public APIs of other packages and avoid internal implementation details.
- Use Protocol and constructor injection to declare contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement operations without side effects as pure functions wherever possible.
- Separate input and output operations involving the file system, external services, or LLMs from business logic.
- Validate AI outputs with Pydantic models or schemas before using them as untrusted input.
- Enclose AI provider-specific APIs and types within adapters or infrastructure boundaries.
- Separate AI execution, routing, fallback, and retry responsibilities behind clean interfaces.
- Use structured data such as concepts and analysis results as inputs for document generation.
- Treat document composition, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of directly assembling Markdown strings.
- Treat automatically derived concepts and human-managed knowledge as independent information sources.
- Avoid duplicating design knowledge across multiple management locations by referencing appropriate single sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic and isolate dependencies on LLMs or external services.
- Use temporary directories or fixtures for file system tests while mocking only uncontrollable external dependencies.
- Match mocks to actual public interfaces rather than relying excessively on internal call counts or implementation details.
- Consolidate shareable logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles while keeping change scopes minimal.
- Maintain code passing ruff, mypy, pytest, and other repository-defined checks.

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
