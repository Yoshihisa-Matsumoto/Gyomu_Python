# Gyomu Concept

US English | [JP 日本語](README.ja.md)

## Overview

This package functions as a core project documentation and concept management tool designed to bridge source code analysis with human-managed knowledge. Its primary purpose is to build structured project models that represent architecture, responsibilities, design intent, and operational insights, serving as a unified knowledge representation for both humans and AI.

The software automatically constructs directory and package concepts by combining metadata and structural insights. Leveraging these models and associated knowledge, it drives robust documentation workflows to render comprehensive, multi-language README files and contextual documentation suited for modern development environments.

## Architecture

The package is organized around collaborating components that divide responsibilities into document generation, concept management, and specialized content building. A central document generation engine orchestrates workflows, data structures, and rendering pipelines, utilizing project contexts to produce final outputs.

Directory and package analysis components handle the structural foundation of the project. They collect dependencies, resolve paths, and manage file summary records, while internal storage modules handle loading, saving, and processing project concept records.

Content construction is distributed across modular section builders. Dedicated builders construct structured components for README files—such as architecture, dependencies, and APIs—as well as specialized LLM context documentation covering design principles, constraints, and architecture.

## Installation

Install using uv.

```bash
uv add gyomu-concept
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` package is used for explicit success and failure representation via Success, Failure, and Result. Additionally, `gyomu-schema` serves as a repository for schemas and common types, `gyomu-infra` handles general foundational processes such as I/O, and `gyomu-ai-compiler` is utilized for LLM processing when creating README and concept documents.

## Development

Contributors must maintain a strict separation between the structured knowledge model and its downstream outputs. The Concept model—which integrates source code analysis with human-managed Knowledge—must remain entirely independent of specific document formats or output languages. When implementing document generation workflows, developers must treat Concept and Knowledge as inputs that are transformed into document-specific structures, ensuring that document-specific definitions such as content translation methods are expressed exclusively within the Concept side rather than hardcoded into rendering logic.

All interactions with artificial intelligence must be strictly decoupled from direct dependencies on AI providers or models by routing every AI-driven process through `gyomu-ai-compiler`. Furthermore, contributors must design source code analysis, Concept construction, and document generation as independent, decoupled responsibilities. Within this modular boundary, developers are required to manage Directory Concepts and Package Concepts according to their distinct granularities and respective responsibilities within project storage.

## Public API

- Document Generation Engine - Orchestrates document generation workflows, structures, definitions, and rendering engines for text and binary outputs.
- Directory Concept Management - Builds and manages directory concepts, file summary records, and project file contexts.
- Package Analysis and Concepts - Collects project dependencies, analyzes package information, and processes package concepts.
- README Builder - Constructs modular README documentation sections including architecture, dependencies, installation, and public APIs.
- LLM Context Builder - Generates specialized LLM context documentation covering design principles, constraints, editing rules, and architecture.

## License

MIT