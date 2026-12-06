# Gyomu Python Analysis

US English | [JP 日本語](README.ja.md)

## Overview

Gyomu Python Analysis is a comprehensive static analysis and workspace management library designed to provide a robust Python source code analysis foundation for Gyomu. Its primary purpose is to parse Python projects and workspaces, extracting code structures, declarations, and dependencies into structured analysis models. 

By consistently managing analysis targets and settings through project and workspace contexts, the package enables analysis results and project states to be handled in reusable formats. This establishes a common analysis infrastructure that empowers upper layers, such as concepts, facts, and docstrings, to seamlessly utilize foundational code intelligence.

## Architecture

The package is organized around collaborating components that divide responsibilities for static analysis, workspace management, and code tracking. Core analysis coordination is handled by the primary analysis components, which initialize project contexts, load modules, and generate metadata. These components rely on specialized analyzers that inspect Python code elements, process abstract syntax trees, and evaluate structural details such as statements, expressions, classes, functions, and imports.

Cross-module references, symbols, and type hierarchies are managed by resolution components, which resolve workspace dependencies, evaluate type expressions, and handle module analysis caches. To support project tracking over time, dedicated snapshot components manage filesystem workspaces, create persistent file and project snapshots, and compute differences to analyze code modifications.

## Installation

Install using uv.

```bash
uv add gyomu-python-analysis
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` library is used for explicit success and failure expressions with Success, Failure, and Result, while `gyomu-schema` and `gyomu-infra` serve as repositories for schemas, common types, and general infrastructure processing such as I/O. 

Additionally, `griffelib` is utilized for Python syntax analysis, and `docstring-parser` is used for parsing docstrings.

## Development

Contributors must ensure that all analysis results are deterministically derived exclusively from source code and project configurations. Project Context and Workspace Context must be used consistently to manage analysis targets and settings, enforcing a strict separation of concerns between project-level analysis and individual source file analysis. All analysis results must be exposed as read-only structured models, ensuring that the underlying source code is never modified during execution. Furthermore, contributors must maintain a design where Python-specific analysis logic is centralized within this common infrastructure, preventing upper layers from taking direct dependencies on underlying analysis library implementation details.

Path resolution must follow consistent rules across the entire project and workspace, while project boundaries and source roots must be managed explicitly. Contributors are required to implement project states as persistent Snapshots to enable efficient reuse by subsequent processes. These Snapshots must strictly represent the current state of the analysis target and remain entirely decoupled from upper-layer processes such as documentation updates.

## Public API

- Python Code Analysis - Parses and extracts metadata, structures, and semantic details from Python source code and AST trees.
- Reference and Type Resolution - Resolves workspace symbols, references, types, and class hierarchies across projects and modules.
- Workspace and Project Management - Manages project workspaces, configurations, package roots, and target files.
- Snapshot and Diff Management - Tracks code modifications, computes differences, and manages persistent project snapshots.
- External Tool Integration - Integrates static analysis and formatting tools such as Mypy and Ruff.

## License

MIT