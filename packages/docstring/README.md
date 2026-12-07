# Gyomu Docstring

US English | [JP 日本語](README.ja.md)

## Overview

This package provides a comprehensive management infrastructure for Python source code docstrings. Its primary mission is to automate the generation, validation, merging, rendering, and safe application of documentation within source files, ensuring reproducible and maintainable code documentation.

The software operates through a robust multi-phase pipeline that parses source declarations, formulates update plans with retry mechanisms, handles structured merges, and verifies modified files using external tools. By cleanly separating docstring analysis, update planning, and change application, it establishes a reliable framework for managing structured document information directly derived from source code.

## Architecture

The package is organized around a robust multi-phase pipeline that divides responsibilities across core components dedicated to error handling, context analysis, update planning, merging, rendering, and file application. 

At the foundational level, dedicated data structures model the lines, sections, and rendered symbols of docstrings, establishing the representations needed for merging and formatting. Collaborating internal implementation modules build source and declaration contexts, construct and validate update plans with retry capabilities, create merge plans, and handle the rendering of formatted docstrings with custom tags and wrapping. 

The update orchestration layer coordinates these components to generate, validate, and apply update and merge plans directly to source code files, concluding the pipeline by verifying and formatting updated files using external tools. Throughout these operations, a specialized error-handling component provides domain-specific exception classes and phase-tracking mechanisms to monitor and report failures across the update process.

## Installation

Install using uv.

```bash
uv add gyomu-docstring
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` package is used for explicit success and failure representation via Success, Failure, and Result. Additionally, `gyomu-schema` serves as a repository for schemas and common types, `gyomu-infra` handles general foundational processing such as I/O, and `gyomu-ai-compiler` is utilized for LLM processing during README and concept creation.

## Development

Contributors must strictly preserve the separation between docstring parsing, document generation, AI content generation, update planning, and source code application. Docstring updates must never be applied implicitly; instead, they must be explicitly represented as an Update Plan before any modification occurs. This ensures that changes remain verifiable, reproducible, and decoupled from the generation logic itself. Furthermore, file operations must strictly rely on normalized path models to guarantee consistent document update processing, even within monorepo environments.

When evolving the codebase, contributors must maintain domain-specific error handling and phase tracking specifically tailored for docstring update failures. Docstrings are treated as structured artifacts directly corresponding to source code structures, requiring precise modeling of their lines, sections, and rendered formats. AI-driven content generation must remain completely isolated from the core docstring management workflows to ensure that programmatic validation, merging, and rendering operate on deterministic, well-bounded inputs.

## Public API

- Docstring Context Analysis - Processes and models source code elements, files, and their documentable members to prepare docstring contexts.
- Update Planning and Validation - Builds, validates, and refines docstring update plans with retry capabilities and conflict handling.
- Docstring Merging - Generates and applies merge plans for updating individual parameters, exceptions, and docstring sections.
- Docstring Rendering and Formatting - Renders, formats, and wraps docstring lines, sections, and custom tags into formatted strings.
- File Update and Verification - Applies planned updates to source files and validates updated code using external formatters.

## License

MIT