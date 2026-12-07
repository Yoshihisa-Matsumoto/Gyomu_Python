# Gyomu Test

## Repository Overview

The `gyomu-test` package is responsible for processing unit test automation and management within Gyomu Python. It systematically supports the design, generation, verification, and maintenance of unit tests by analyzing existing code, tests, helpers, and project design knowledge rather than solely relying on LLM-based code generation. 

The package employs a Human-in-the-Loop approach for architectural decisions that exceed LLM judgment, persisting approved decisions to prevent redundant prompts. Additionally, it provides core utilities for managing parameter default configurations and helper function inventories, while supporting code generation, reconciliation, and project analysis error handling.

## Package Responsibilities

- Manage parameter default configurations for primitives and symbols.
- Handle helper function inventories, code generation, and file reconciliation.
- Provide specialized error handling and diagnostics for project inventory and parameter analysis.

## Architecture

The `src/gyomu_test` package is organized into core structural areas comprising error handling and helper utilities. 

- **`src/gyomu_test/error`**: Defines custom exception classes and error data structures responsible for handling specific failures encountered during project analysis, inventory validation, missing annotations, invalid references, and parameter resolution.
- **`src/gyomu_test/helper`**: Acts as a container for core modular components that manage parameter default configurations and helper function inventories. It branches into two primary subdirectories:
  - **`src/gyomu_test/helper/defaults`**: Manages parameter default configurations for primitives and symbols. Its internal modules handle loading, saving, resolution, requirements handling, aggregation of referenced types, and validation, utilizing resolvers and data models where loading/saving and requirements modules interact to resolve configurations and missing defaults.
  - **`src/gyomu_test/helper/inventory`**: Manages helper function inventories by coordinating path resolution, configuration handling, function source code generation, collection, migration, reconciliation, and file updates.

## Design Principles

- Maintain a structured intermediate representation of concepts to enable the reuse of project knowledge across multiple generation processes.
- Establish explicit architectural boundaries by preventing the LLM from managing all test design unconditionally or automatically modifying production code to resolve test failures.
- Prohibit weakening, deleting, or skipping assertions solely to achieve passing test results, preserving test integrity and the validity of expected outcomes.
- Support test design, dependency management, and navigation through traceable relationships between models, helpers, fixtures, and test cases.
- Automate validation processes and constrain automated repair loops to correct test code based on verification results while preserving human-approved design decisions for future reuse.

## Important Constraints

- Do not delegate test design entirely to LLMs without conditions.
- Do not weaken assertions, delete tests, or skip tests solely for the purpose of making tests pass.
- Do not automatically modify production code in response to issues detected during test verification.
- Maintain the runtime dependencies on `gyomu-schema`, `gyomu-infra`, `gyomu-python-analysis`, `gyomu-ai-compiler`, `gyomu-config`, and `returns`.
- Preserve the existing public export structure of 70 symbols.

## Editing Rules

- Explicitly specify parameter and return types for public APIs and main application functions.
- Maintain type-safe implementations that comply with strict mypy settings.
- Avoid Any and type-checking suppressions, limiting their scope and justification when necessary.
- Define and validate structured data at external boundaries, persistent storage, and serialization using Pydantic models.
- Use appropriate data structures such as dataclasses for internal state representation.
- Do not duplicate data structures or constraints for the same concept across multiple locations.
- Express expected application failures explicitly using returns.Result, Success, and Failure.
- Do not use exceptions for expected operational failures, and handle exceptions appropriately at boundaries.
- Design package dependencies to flow from upper workflows to lower functionalities without circular dependencies.
- Depend only on public APIs of other packages rather than internal implementation details.
- Use Protocols and constructor injection to specify contracts for external dependencies and interchangeable logic.
- Design based on current responsibilities and changes rather than speculative future abstractions.
- Implement side-effect-free operations as pure functions wherever possible.
- Separate I/O operations involving the file system, external services, or LLMs from business logic.
- Treat AI output as untrusted input and validate it with Pydantic models before use.
- Isolate dependencies on AI provider-specific APIs and types within adapters and infrastructure boundaries.
- Design interfaces that separate AI execution, routing, fallback, and retry from callers.
- Use structured data such as concepts and analysis results as inputs for documentation generation.
- Treat document structure, content, translation, and rendering as independent responsibilities.
- Use structured intermediate representations like Document instead of directly assembling Markdown strings.
- Treat concepts derived from source code and human-managed knowledge as independent information sources.
- Update tests when observable behavior changes.
- Keep unit tests deterministic by isolating dependencies on LLMs and external services.
- Use actual temporary directories or fixtures for file system tests, mocking only external service dependencies.
- Base mocks on public interfaces without depending excessively on internal call counts or implementation details.
- Consolidate shared logic into existing packages without duplicating implementations.
- Evaluate standard libraries and existing dependencies before adding new dependency packages.
- Follow existing naming conventions, package structures, and code styles while keeping changes minimal.
- Maintain passing states for all repository linters and test suites including ruff, mypy, and pytest.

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
