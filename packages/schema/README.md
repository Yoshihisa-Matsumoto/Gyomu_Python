# Gyomu Schema

US English | [JP 日本語](README.ja.md)

## Overview

The package provides canonical data schemas and validation models for the Gyomu ecosystem, acting as the foundational layer for shared types, error definitions, and utility components. Its primary purpose is to define explicit data contracts for functional domains such as Python analysis, structured documents, knowledge management, and application snapshots. 

By establishing these standardized representations using Pydantic, the package ensures rigorous type safety and data consistency across system components. This design enables seamless data exchange between modules while maintaining loose coupling and clean boundaries throughout the architecture.

## Architecture

The package is organized around dedicated domains, dividing responsibilities into specialized Pydantic-based schema models and error handling architectures. Responsibilities are partitioned into distinct subdirectories that collaborate to provide canonical data structures for the Gyomu ecosystem.

Python AST analysis is handled by dedicated schemas that model source code structures, expressions, statements, and types. Concurrently, structured document schemas manage document content elements, logical sections, translation instructions, and validation rules. Knowledge domain schemas organize specialized information such as coding guidelines, developer operational knowledge, project roadmaps, and technical integration references. 

A unified error handling architecture establishes a consistent foundation for application errors. It provides domain-specific classifications—covering AI, configuration, database, IO, timeout, translation, and validation errors—alongside associated error resolutions and retry strategies. Application support components complement these domains by supplying conversation message schemas, configuration models, option definitions, and utility structures.

## Installation

Install using uv.

```bash
uv add gyomu-schema
```

## Dependencies

This package requires Pydantic version 2.x for schema definition, data validation, and serialization or deserialization. For runtime dependencies, it utilizes Pydantic and the returns library to handle explicit success and failure expressions using Success, Failure, and Result.

## Development

Contributors must maintain this package as an independent foundation that Gyomu packages can utilize without introducing reverse dependencies. All shared data contracts across multiple packages must reside here, using Pydantic schemas for data handled at external boundaries such as JSON, persistence, and MCP. Internal implementation details that are restricted to local processing must not be exposed as public Pydantic schemas. Furthermore, contributors must apply comprehensive annotations to all Pydantic schemas, as these annotations serve runtime type information as well as AI code generation, documentation generation, and knowledge generation.

To preserve type safety and prevent value missubstitution, contributors must model identifiers, paths, and meaningful values as distinct types whenever possible. APIs must be designed to be immutable and declarative. Protocols should be established strictly as interface contracts separated from implementations, housing only those interfaces that are shared across multiple packages without belonging to a single package's specific responsibilities. Domain-specific protocols and generic utilities must remain free of business logic, while application-level error definitions must adhere to a consistent error structure to ensure uniform error handling across the system.

## Public API

- Python AST Schema Modeling - Defines comprehensive data structures and analysis models for parsing and representing Python Abstract Syntax Trees, including expressions, statements, types, and structural components.
- Structured Document Schemas - Provides structured schemas for document content elements, logical sections, validation rules, and translation strategies for document processing.
- Application Error Hierarchy - Defines a unified error handling architecture with domain-specific classifications, retry strategies, and error resolutions.
- Knowledge Domain Schemas - Defines structured schemas for organizing knowledge domains, such as coding guidelines, operational development knowledge, package roadmaps, and technical integration references.
- Application Support and Utilities - Provides conversation message schemas, configuration models, option definitions, and utility structures to support application operations.

## License

MIT