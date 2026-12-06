# Gyomu Concept

US English | [JP 日本語](README.ja.md)

## Overview

Gyomu Concept serves as a core project documentation and concept management package designed to structure project architectures, responsibilities, design intentions, and operational knowledge. 

Its primary purpose is to combine insights from source code analysis with human-managed knowledge, establishing a unified knowledge representation that both humans and artificial intelligence can utilize effectively. 

By analyzing package metadata and directory structures, the package automatically builds structured project models and drives robust document-building workflows to render multi-language project documentation and context for large language models.

## Architecture

The package is organized around collaborating components that divide responsibilities across document generation, concept management, and specialized content building. The document generation engine orchestrates workflows, context initialization, and rendering for text and binary outputs using project contexts and configuration definitions.

Directory and package management components analyze project structures and metadata, collecting dependencies, resolving paths, and managing file summary records within project storage. These internal modules handle loading, processing, and persisting directory and package concepts.

Documentation sections are constructed by modular builders. The README builder assembles structural parts such as architecture, dependencies, and public APIs, while the LLM context builder generates specialized sections covering design principles, constraints, editing rules, and architecture to support multi-language project documentation.

## Installation

Install using uv.

```bash
uv add gyomu-concept
```

## Dependencies

This package relies on several runtime dependencies to function. It uses the `returns` package for explicit success and failure expression through Success, Failure, and Result. Additionally, it integrates `gyomu-schema` for schemas and common types, `gyomu-infra` for general infrastructure processing such as I/O, and `gyomu-ai-compiler` for LLM processing when creating READMEs and concepts.

## Development

Contributors must enforce a strict separation of concerns by decoupling source code analysis, Concept construction, and document generation into independent modules. The core Concept model must remain strictly agnostic of any specific document format or output language, serving purely as a structured knowledge model that bridges source code insights with human-managed Knowledge. When processing documentation content or handling translations, contributors must define these behaviors directly within the Concept rather than embedding them into execution logic, ensuring that document-specific requirements stay out of the generation pipeline.

All interactions involving artificial intelligence must be strictly routed through `gyomu-ai-compiler` to prevent any direct coupling to specific AI providers or underlying models. When extending or maintaining project storage for directory and package concepts, contributors must treat these concepts as multi-granularity knowledge units that accurately reflect the underlying architecture, responsibilities, design intent, and operational knowledge. The documentation generation workflow must rely exclusively on these structured Concept records and human-managed Knowledge as inputs, transforming them into structured README sections and LLM context documentation without leaking implementation details from the analysis phase.

## Public API

- Document Generation Engine - Orchestrates document generation workflows, structures, definitions, and rendering engines for text and binary outputs.
- Directory Concept Management - Builds and manages directory concepts, file summary records, and project file contexts.
- Package Analysis and Concepts - Collects project dependencies, analyzes package information, and processes package concepts.
- README Builder - Constructs modular README documentation sections including architecture, dependencies, installation, and public APIs.
- LLM Context Builder - Generates specialized LLM context documentation covering design principles, constraints, editing rules, and architecture.

## License

MIT