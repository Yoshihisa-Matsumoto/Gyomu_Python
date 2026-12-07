# Gyomu Schema

US English | [JP 日本語](README.ja.md)

## Overview

The package serves as the foundational data layer for the Gyomu ecosystem, establishing canonical schemas and validation models using Pydantic. Its primary purpose is to define shared contracts for data exchanged across various system functions, including Python analysis, structured documents, knowledge management, and application snapshots. 

By centralizing these schemas, type definitions, error hierarchies, and protocols, the package ensures strict type safety and data consistency throughout the ecosystem. This design maintains loosely coupled dependencies between individual packages while providing reliable, standardized data representations for application workflows.

## Architecture

The package is organized around dedicated domains that provide canonical data schemas and validation models using Pydantic. Responsibilities are divided into specialized structural components that handle distinct operational and analytical requirements within the ecosystem.

Python AST analysis is supported by models representing code structures, expressions, statements, and type systems. Structured document management is handled by components defining content elements, logical sections, translation instructions, and validation rules, where document sections contain the relevant content and instructions. Knowledge management domains are organized through dedicated schemas for coding guidelines, operational development knowledge, project roadmaps, and technical integration references.

Additionally, a unified error handling architecture provides a foundational base error infrastructure alongside domain-specific classifications such as AI, configuration, database, IO, timeout, translation, and validation errors, complete with recovery strategies and resolutions. Application operations are further supported by conversation message schemas, configuration models, option definitions, and utility structures.

## Installation

Install using uv.

```bash
uv add gyomu-schema
```

## Dependencies

This package requires Pydantic version 2.x, as it is designed assuming Pydantic Version 2. 

For runtime dependencies, it utilizes Pydantic for schema definition, data validation, serialization, and deserialization. Additionally, it uses the returns library to provide explicit success and failure representations through Success, Failure, and Result.

## Development

Contributors must enforce strict boundaries to maintain this package as an independent, shared foundation that other Gyomu packages do not depend on. All canonical data schemas for external boundaries—such as JSON, persistence, and MCP—must be defined strictly as Pydantic models. To maximize utility for AI-driven code generation, document generation, and knowledge creation, Pydantic schema annotations must never be omitted. Furthermore, contributors should enforce type safety by representing distinct concepts like IDs and paths as explicit types to prevent value mix-ups, while reserving Pydantic schemas exclusively for shared data contracts rather than internal implementation details.

Interfaces and utilities must adhere to specific structural constraints. Protocols must be defined here only when they represent shared interface contracts spanning multiple packages without belonging to a single package's specific responsibilities. Domain-specific protocols must remain within their respective packages. Additionally, generic utilities must be implemented without carrying any specific Gyomu business logic, and APIs must be designed to be as immutable and declarative as possible to preserve architectural consistency and loose coupling across the entire system.

## Public API

- Python AST Schema Modeling - Defines comprehensive data structures and analysis models for parsing and representing Python Abstract Syntax Trees, including expressions, statements, types, and structural components.
- Structured Document Schemas - Provides structured schemas for document content elements, logical sections, validation rules, and translation strategies for document processing.
- Application Error Hierarchy - Defines a unified error handling architecture with domain-specific classifications, retry strategies, and error resolutions.
- Knowledge Domain Schemas - Defines structured schemas for organizing knowledge domains, such as coding guidelines, operational development knowledge, package roadmaps, and technical integration references.
- Application Support and Utilities - Provides conversation message schemas, configuration models, option definitions, and utility structures to support application operations.

## License

MIT