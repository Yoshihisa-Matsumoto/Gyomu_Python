# Gyomu Python Analysis

US English | [JP 日本語](README.ja.md)

## Overview

Gyomu Python Analysis is a comprehensive static analysis and workspace management library designed to provide a robust Python source code analysis infrastructure. Its primary purpose is to parse Python projects and workspaces, extracting code structures, declarations, and dependencies into structured analysis models. 

The package consistently manages analysis targets and configurations through project and workspace contexts. By handling analysis results and project states in a reusable format, it establishes a shared foundation that upper layers like concepts, facts, and docstrings can reliably utilize.

## Architecture

The package is organized around collaborating components that divide responsibilities across analysis, workspace management, symbol resolution, and snapshot tracking. Core analysis modules coordinate module loading, workspace initialization, and metadata extraction, relying on specialized AST and semantic analyzers to parse Python code elements, classes, functions, and dependencies.

The resolution component handles cross-module symbols, type hierarchies, and references within the workspace context. Concurrently, the snapshot component manages persistent project states by tracking modifications, computing differences, and validating changes over time. Together, these structural layers integrate static analysis capabilities to parse source code, resolve dependencies, and manage project workspaces.

## Installation

Install using uv.

```bash
uv add gyomu-python-analysis
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` package is used for explicit success and failure representations, while `gyomu-schema` and `gyomu-infra` serve as the repository for schemas, common types, and general infrastructure processing such as I/O. 

Additionally, `griffelib` is utilized for Python syntax parsing, and `docstring-parser` is required for docstring analysis.

## Development

Contributors must enforce a strict separation of concerns between project-level analysis and individual source file analysis, maintaining independent responsibilities across these boundaries. All analysis results must be derived deterministically from the source code and project configuration, and provided strictly as read-only structured models that never modify the underlying source code. Project configuration, workspace structure, and analysis targets must be managed consistently through the Project Context and Workspace Context. Furthermore, path resolution must follow uniform rules across the entire project and workspace, while Python-specific analysis logic must remain centralized within the common infrastructure to prevent upper layers from depending directly on parser implementation details.

Project states must be persisted as Snapshots to enable reuse by subsequent processes, with Snapshots strictly representing the current state of the analysis target while remaining separated from upper-level processing such as document updates. Contributors are required to explicitly manage the project boundaries and source roots of analysis targets to preserve the integrity of the structured analysis models. Any changes to the codebase and the management of snapshots over time must adhere to these structural boundaries, ensuring that the architecture remains robust, deterministic, and decoupled from external consumers like Concept, Facts, and Docstring layers.

## Public API

- Python Code Analysis - Parses and extracts metadata, structures, and semantic details from Python source code and AST trees.
- Reference and Type Resolution - Resolves workspace symbols, references, types, and class hierarchies across projects and modules.
- Workspace and Project Management - Manages project workspaces, configurations, package roots, and target files.
- Snapshot and Diff Management - Tracks code modifications, computes differences, and manages persistent project snapshots.
- External Tool Integration - Integrates static analysis and formatting tools such as Mypy and Ruff.

## License

MIT