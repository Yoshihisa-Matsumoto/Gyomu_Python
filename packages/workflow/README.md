# Gyomu Workflow

US English | [JP 日本語](README.ja.md)

## Overview

The `gyomu-workflow` package serves as the core workflow engine for the Gyomu CLI, providing an orchestration foundation to execute code analysis, concept generation, and documentation generation as a unified pipeline. 

Its primary purpose is to manage execution order and monitor checkpoints and artifact states, enabling process resumption and incremental updates. By separating individual processing logic from overall workflow control, the package achieves reproducible and maintainable project operations. 

It orchestrates snapshot generation pipelines, project structure validation, and test helper management through robust mechanisms for checkpoint-based execution, target resolution, content generation actions, and automated project repairs.

## Architecture

The `gyomu-workflow` package is organized into collaborating components that divide responsibilities across workflow execution, structural validation, and test management. The package root coordinates overall workflow logic, user interaction prompts, and configuration migrations.

Specific operational domains are handled by dedicated sub-components. The snapshot module manages the end-to-end execution of snapshot pipelines, utilizing checkpoint tracking, input fingerprint validation, and target resolution to drive content generation actions for documentation, packages, and LLM contexts. 

Simultaneously, the project component focuses on Python package structure validation and automated structural repairs for missing files and symbols. Finally, the test management components handle test helper inventories, parameter definitions, type parameter defaults, and the migration of default settings across helper files.

## Installation

Install using uv.

```bash
uv add gyomu-workflow
```

## Dependencies

This package requires Pydantic version 2.x as a compatibility requirement. 

For runtime dependencies, the package relies on pydantic for schema definition, data validation, and serialization or deserialization. It also utilizes gyomu-schema for schemas and common types, gyomu-infra for general I/O infrastructure processing, gyomu-python-analysis for Python package and file analysis, gyomu-docstring for updating Python file docstrings, and gyomu-concept for creating directory concepts, package concepts, and README.md files.

## Development

Contributors must maintain a strict separation of concerns between workflow orchestration and individual task implementation. Workflows are responsible solely for managing the execution order, conditional logic, and step-by-step progression of pipelines, while leaving detailed processing to independent Actions. To preserve modularity and reusability, workflows must not depend directly on the implementation details of lower-level packages. Instead, all lower-level operations, such as snapshots and change detection, must be delegated exclusively through defined interfaces, and the package itself must remain entirely agnostic of consumption layers like CLIs or MCPs.

State management relies on decoupling checkpoints from the physical presence of generated artifacts. Checkpoints must be treated strictly as historical records of a step's successful execution rather than direct indicators of current file existence; consequently, if a generated artifact is missing, the workflow must re-execute the necessary processing regardless of the checkpoint status. Furthermore, contributors must ensure that execution control fails fast, halting subsequent steps immediately upon any step failure, and that workflows operate independently of state-inspection mechanics by relying on specialized external packages for snapshot and change detection responsibilities.

## Public API

- Snapshot Workflow Execution - Executes snapshot pipelines, managing request validation, workspace and project target resolution, and incremental updates through checkpoints and input fingerprints.
- Content Generation Actions - Provides generators and processors for documentation, packages, directories, READMEs, and LLM contexts within snapshot pipelines.
- Project Structure Validation and Repair - Validates Python package structures, project symbols, and pyproject configurations, while offering automated structural repairs.
- Test Helper Management - Manages test helper inventories, parameter definitions, type parameter defaults, and helper file validation.
- User Interaction and Configuration - Supports user interaction prompts, confirmations, and configuration migration utilities.

## License

MIT