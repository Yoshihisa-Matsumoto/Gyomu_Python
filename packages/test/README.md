# Gyomu Test

US English | [JP 日本語](README.ja.md)

## Overview

The package provides core utilities for managing parameter default configurations and helper function inventories to support comprehensive unit test creation and management within Python projects. 

Its primary purpose is to systematically assist with test design, generation, verification, and maintenance by analyzing existing code, tests, helpers, and project design knowledge, rather than relying solely on basic code generation. 

To ensure high quality, the system employs a human-in-the-loop approach for complex design choices where language models struggle. Human-approved decisions are persistently stored to prevent redundant prompts, ensuring a reliable and streamlined testing workflow.

## Architecture

The `gyomu_test` package is organized into modular components that divide responsibilities between parameter default management, helper function inventories, and error handling. 

The parameter default management subsystem handles loading, saving, resolution, aggregation, and validation of configurations for primitive types and symbols across standard, workspace, and project levels. It relies on dedicated resolvers and models to process requirements and validate file parameters. 

The helper function inventory subsystem manages path resolution, configuration handling, and source code generation. It collaborates to collect, migrate, reconcile, and update helper inventories and files. 

Supporting these core functional areas, the error handling component defines custom exception classes and specialized data structures. These components diagnose and manage specific failures encountered during project analysis, inventory validation, missing type annotations, invalid references, and parameter resolution issues.

## Installation

Install using uv.

```bash
uv add gyomu-test
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` package is used for explicit success and failure expressions via Success, Failure, and Result. Additionally, `gyomu-schema` serves as a repository for schemas and common types, `gyomu-infra` handles general foundational processes such as I/O, `gyomu-python-analysis` supports Python analysis, and `gyomu-ai-compiler` is utilized for LLM processing.

## Development

Contributors must build the architecture around a strict Human-in-the-Loop paradigm, ensuring that LLMs never make unverified decisions on complex design choices. Every design judgment approved by a human must be systematically persisted so that the system never prompts for the same decision repeatedly. Contributions must maintain a clear separation between automated generation and explicit human oversight, anchoring all future test generation and maintenance in these stored approvals.

The codebase relies on strict boundaries between data model analysis, test specification, environment configuration, and navigation. Contributors must implement automated validation pipelines using pytest, mypy, and Ruff to inspect generated artifacts. When errors occur, code contributions must utilize the designated limited repair loop to classify problems into test code issues, implementation issues, or environmental issues, restricting automated fixes to the parameters defined by these diagnostics.

Contributions must directly support the creation of testing data foundations by generating helper functions from data models and tracking existing helpers. Architectural additions must preserve the ability to manage test specifications, design test dependencies and execution environments, and navigate available helpers, fixtures, and test cases for any target model. All new code must reinforce the systematic management of test implementation, verification, and maintenance without introducing unverified abstractions.

## Public API

- Parameter Default Management - Load, save, resolve, and validate parameter default configurations for primitive types and symbols across standard, workspace, and project levels.
- Helper Function Inventory - Collect, reconcile, migrate, and update helper function inventories and generate corresponding Python source code.
- Error Handling and Diagnostics - Define custom exception classes and error structures for handling project inventory errors, missing type annotations, and parameter resolution issues.

## License

MIT