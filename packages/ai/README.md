# Gyomu AI

US English | [JP 日本語](README.ja.md)

## Overview

Gyomu AI is a Python library that serves as an abstraction and integration layer over Pydantic AI. Its primary mission is to provide a unified AI execution foundation within the Gyomu project. 

The library absorbs differences among AI providers and SDKs. By offering a standardized framework for execution, model routing, retries, fallbacks, and error handling, it prevents dependent packages from coupling directly to specific underlying providers.

## Architecture

Gyomu AI is structured into collaborating components that divide responsibilities across provider integration, runtime management, tool definition, foundational modeling, and error handling.

The provider integration component links standard AI abstractions to Pydantic AI by managing model registries, dynamic routing, fallback logic, prompt construction, and result mapping. Supporting this execution layer, the runtime management component handles execution contexts, configuration policies, observers, and result structures for text, object generation, streaming, and embeddings.

The tool definition component houses core domain logic, configurations, and result structures for executing tools within workflows, complemented by public error handling. Finally, foundational model components supply essential type aliases and enumeration keys for identifying models and buckets, while dedicated error components define custom exception classes for model routing and route table operations.

## Installation

Install using uv.

```bash
uv add gyomu-ai
```

## Dependencies

This package requires Pydantic AI version 2.x, as it is designed assuming version 2.

For runtime dependencies, the package relies on pydantic ai for general LLM processing. Additionally, it uses returns for explicit success and failure representation via Success, Failure, and Result, while gyomu-schema serves as a repository for schemas and common types, and gyomu-infra handles general infrastructure processing such as I/O.

## Development

Contributors must strictly enforce the abstraction boundary between Gyomu and underlying AI services, ensuring that provider-specific SDKs are never exposed directly to consumers. All AI operations must flow exclusively through the defined routing mechanism rather than bypassing registries or invoking providers ad-hoc. When transient failures occur during execution, code changes must preserve and adhere to the established retry strategies. Furthermore, implementations must leverage available fallbacks to seamlessly shift execution to alternative AI routes when primary paths fail.

Error handling must maintain a structured approach by encapsulating failures with detailed diagnostic context, including the root cause and the specific execution phase. Contributions must also ensure that any provider-specific outputs are rigorously translated into Gyomu's standard result formats before returning them to callers. Any extensions to models, prompts, agents, or tools must integrate cleanly into these standardized abstractions and policies without introducing direct provider dependencies.

## Public API

- Model Routing and Provider Integration - Provides model registry management, dynamic routing, and fallback logic for AI operations using Pydantic AI integration.
- AI Execution and Runtime Management - Manages runtime parameters, execution context, policies, and streaming results for AI text generation, structured object generation, and embeddings.
- AI Tool Definition and Execution - Defines abstractions, configurations, and error handling for executing tools within AI workflows.
- Core Models and Error Handling - Defines core identifiers, type aliases, and custom exception structures for model references and route operations.

## License

MIT