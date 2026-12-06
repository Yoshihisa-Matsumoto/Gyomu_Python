# Gyomu AI Compiler

US English | [JP 日本語](README.ja.md)

## Overview

The package provides an AI processing compilation and execution infrastructure for the Gyomu project. Its primary purpose is to transform AI processing definitions and contexts from upper-level packages into essential components such as routes, prompts, execution strategies, and validations, executing them consistently through gyomu-ai.

To achieve this, the software supplies specialized AI-driven compilation pipelines and rendering engines dedicated to software documentation tasks. It leverages structured schemas, context models, and execution workflows to handle automated documentation updates, context generation, document translation, and conceptual analysis.

## Architecture

The `gyomu-ai-compiler` package is organized into specialized AI-driven compilation pipelines and rendering engines that divide responsibilities across distinct functional domains. Data modeling and schema definitions establish the foundational structures for deterministic code analysis, including declaration and file contexts used alongside update plans for docstrings, reasoning, risks, and replacement actions.

Rendering engines manage prompt management, centralized template loading, and the construction of conversation messages and user data structures. These renderers map specific section identifiers across distinct pipelines, handling architecture, design principles, editing rules, and documentation sections for both LLM context generation and README building.

Execution workflows handle active transformations, such as document translation. The translation executor coordinates content updates by integrating prompt building, temporary state handling, validation error formatting, and retry mechanisms with attempt limits to ensure reliable output generation across the package pipelines.

## Installation

Install using uv.

```bash
uv add gyomu-ai-compiler
```

## Dependencies

This package relies on several runtime dependencies to function. The `returns` package is used for explicit success and failure representation via Success, Failure, and Result. Additionally, `gyomu-schema` serves as a repository for schemas and common types, `gyomu-infra` handles general foundational processing such as I/O, and `gyomu-ai` is utilized for LLM processing.

## Development

Contributors must strictly enforce the separation of concerns by delegating all direct AI model and provider interactions to `gyomu-ai`, ensuring that no provider-specific logic leaks into the compiler. AI tasks must be decoupled from their underlying model configurations by utilizing Routes for identification, while all necessary inputs, context transformations, and prompt assembly operations are performed exclusively on the compiler side. 

All interactions with the execution layer mandate the use of explicit Prompts, structured Schemas, and predefined Validators to verify AI outputs before consumption. Contributors are required to handle execution failures through structured Errors that retain diagnostic context such as the failure cause and execution phase, while relying strictly on built-in Retry strategies for execution recovery rather than implementing custom retry mechanisms.

## Public API

- Docstring Update Generation - Define schemas, plans, and actions for generating and applying deterministic AI-driven docstring updates.
- LLM Context and Documentation Rendering - Build conversation messages, user data structures, and prompt mappings for generating LLM context and documentation sections.
- Declaration and File Context Modeling - Model file contexts, declaration details, and metadata required for parsing and updating code documentation.
- Translation Pipeline Execution - Execute document translation workflows with retry mechanisms, state tracking, and validation error formatting.
- Prompt Management - Provide centralized prompt template loading and section-specific prompt mapping capabilities.

## License

MIT