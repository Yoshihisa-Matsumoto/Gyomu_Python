# Gyomu AI Compiler

US English | [JP 日本語](README.ja.md)

## Overview

The package serves as the AI processing compilation and execution infrastructure within the Gyomu project. Its primary purpose is to transform AI processing definitions and contexts provided by upper-level packages into structured components such as routes, prompts, execution strategies, and validation rules, executing them consistently through gyomu-ai.

To achieve this, the software provides a collection of specialized AI-driven compilation pipelines and rendering engines dedicated to software documentation tasks. It utilizes structured schemas, context models, and execution workflows to support automated documentation updates, context generation, README building, translation, and concept analysis.

## Architecture

The gyomu-ai-compiler package is organized into specialized AI-driven compilation pipelines and rendering engines that divide responsibilities across schema definition, context modeling, content rendering, and execution workflows. 

The architecture is structured around distinct functional pipelines. The docstring update components collaborate through dedicated schema definitions and file or declaration context models to generate deterministic AI update plans, actions, and replacement values. Meanwhile, dedicated rendering engines manage prompt mapping, conversation message building, and user data structures for LLM context sections and README generation. 

A translation execution component handles document transformation workflows, coordinating content translation through integrated retry support, state tracking, and validation error formatting. Together, these collaborating components transform, analyze, and compile software documentation and project metadata.

## Installation

Install using uv.

```bash
uv add gyomu-ai-compiler
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` package is used for explicit success and failure representation via Success, Failure, and Result. Additionally, `gyomu-schema` serves as the repository for schemas and common types, `gyomu-infra` provides general infrastructure processing such as I/O, and `gyomu-ai` handles LLM processing.

## Development

Contributors must strictly decouple AI task definitions from model configurations by routing all tasks through explicit Route identifiers, ensuring that underlying provider details never leak into the codebase. All AI interactions must rely exclusively on the `gyomu-ai` execution mechanism rather than direct provider access. Inputs must be systematically assembled into explicit Prompt structures with clear contexts, while outputs require rigorous verification via defined Schemas and Validators prior to consumption. Furthermore, execution failures must be handled as structured Errors carrying diagnostic details such as execution phases and root causes, and any necessary retries must be managed strictly through defined Retry strategies.

All transformations, context assemblies, and pipeline compositions must occur exclusively within the Compiler side to prevent provider-specific logic from entering the core architecture. Contributors are required to maintain Pipelines as modular, reusable components that ingest project metadata, documentation, and context to produce deterministic execution plans. By preserving these boundaries, the package maintains a consistent, provider-agnostic foundation for compiling and executing AI processes across the Gyomu project.

## Public API

- Docstring Update Generation - Define schemas, plans, and actions for generating and applying deterministic AI-driven docstring updates.
- LLM Context and Documentation Rendering - Build conversation messages, user data structures, and prompt mappings for generating LLM context and documentation sections.
- Declaration and File Context Modeling - Model file contexts, declaration details, and metadata required for parsing and updating code documentation.
- Translation Pipeline Execution - Execute document translation workflows with retry mechanisms, state tracking, and validation error formatting.
- Prompt Management - Provide centralized prompt template loading and section-specific prompt mapping capabilities.

## License

MIT