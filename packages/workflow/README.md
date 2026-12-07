# Gyomu Workflow

US English | [JP 日本語](README.ja.md)

## Overview

The package serves as the core workflow engine for the Gyomu CLI, providing an orchestration foundation to execute code analysis, concept generation, and documentation generation as a unified pipeline. Its primary purpose is to manage execution order and monitor state using checkpoints, enabling process resumption and incremental updates. 

By separating individual processing implementations from overall workflow control, the engine ensures reproducible and maintainable project execution. It supports robust orchestration for snapshot generation, project structure validation, target resolution, content generation actions, and automated project repairs.

## Architecture

The `gyomu-workflow` package is organized around a core workflow pipeline that coordinates snapshot execution, project validation, and test utilities. Responsibilities are divided into specialized components that collaborate to manage pipelines, validate structures, and handle user interaction.

The snapshot subsystem manages execution pipelines, handling request validation, workspace and project target resolution, and incremental updates through checkpoints and input fingerprints. It drives various content generation actions for documentation, packages, directories, and LLM contexts.

The project subsystem handles Python package structure validation, symbol verification, and automated structural repairs for missing files and configurations. Simultaneously, the test subsystem manages helper inventories, parameter definitions, type parameter defaults, and configuration migrations. The root package level unifies these components while coordinating user interaction prompts, confirmations, and migration utilities.

## Installation

Install using uv.

```bash
uv add gyomu-workflow
```

## Dependencies

This package is designed for Pydantic version 2.x compatibility. 

It requires several runtime dependencies, including pydantic for schema definition, data validation, serialization, and deserialization. Additionally, it relies on gyomu-schema for schemas and common types, gyomu-infra for I/O and general infrastructure processing, gyomu-python-analysis for Python package and file analysis, gyomu-docstring for updating Python file docstrings, and gyomu-concept for creating directory concepts, package concepts, and README.md files.

## Development

Contributors must enforce a strict separation between workflow orchestration and individual processing logic. Workflows are restricted to managing execution order and conditional checks, delegating all detailed implementation, snapshot management, and change detection to specialized underlying packages through defined interfaces. Individual workflow steps must remain independent Actions, and the orchestrator must operate free from any direct dependence on lower-level implementation details or specific usage interfaces like CLIs and MCPs.

State management relies on treating checkpoints strictly as historical records of past step success, distinct from the physical existence of current artifacts. If a required artifact is missing, the corresponding process must re-execute regardless of a completed checkpoint status. Execution flows must enforce explicit success and failure handling, immediately halting subsequent pipeline execution upon any step failure. Additionally, workflows must coordinate configuration migrations and user prompts cleanly without absorbing the underlying responsibilities of the delegated packages.

## Public API

- Snapshot Workflow Execution - Executes snapshot pipelines, managing request validation, workspace and project target resolution, and incremental updates through checkpoints and input fingerprints.
- Content Generation Actions - Provides generators and processors for documentation, packages, directories, READMEs, and LLM contexts within snapshot pipelines.
- Project Structure Validation and Repair - Validates Python package structures, project symbols, and pyproject configurations, while offering automated structural repairs.
- Test Helper Management - Manages test helper inventories, parameter definitions, type parameter defaults, and helper file validation.
- User Interaction and Configuration - Supports user interaction prompts, confirmations, and configuration migration utilities.

## License

MIT