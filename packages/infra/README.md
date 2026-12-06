# Gyomu Infra

US English | [JP 日本語](README.ja.md)

## Overview

`gyomu-infra` is an infrastructure and utility package that provides core foundational services for the Gyomu ecosystem. Its primary purpose is to centralize interactions with external environments and systems, supplying essential capabilities such as file operations, configuration loading, CSV processing, archive management, and database access. 

By consolidating processing that relies on external libraries and execution environments into this single package, the architecture prevents upper-level packages from directly depending on infrastructure implementation details. This establishes a clean separation of concerns, enabling consistent and maintainable application development across the entire ecosystem.

## Architecture

The `gyomu-infra` package is organized into a set of specialized, collaborating components that divide foundational responsibilities across data processing, system operations, and domain services. The architecture separates concerns into dedicated modules for structured data parsing, filesystem interactions, stream processing, subprocess execution, and business logic translation.

Structured data exchange and persistence are handled by dedicated components that manage CSV parsing, serialization, and Pydantic validation, alongside relational database integration using SQLAlchemy for schema mapping and repository patterns. System-level operations are delegated to utility components responsible for file I/O, recursive searching, archive manipulation, and synchronous or background subprocess execution.

Domain-specific capabilities, such as business calendars, parameter access, and variable translation, are encapsulated to support core application needs. Additionally, application-wide utilities provide shared support for configuration loading, structured logging, and cryptographic hashing, ensuring clean separation between low-level system utilities and high-level business logic.

## Installation

Install using uv.

```bash
uv add gyomu-infra
```

## Dependencies

This package is designed for Pydantic version 2.x compatibility. 

For runtime operations, it relies on Pydantic for schema definition, data validation, and serialization or deserialization. It also uses returns to provide explicit success and failure expressions through Success, Failure, and Result, and utilizes SQLAlchemy for database access.

## Development

Contributors must ensure that all processes involving input, output, and side effects with the external environment are strictly aggregated into this shared infrastructure. Specific APIs from external libraries must be encapsulated behind Gyomu's interfaces and common processing layers to prevent upper packages from directly depending on implementation details. Functions such as the file system, database, configuration, and data conversion must maintain clear separations of responsibility, while data acquired externally should be handled in combination with Schema-based validation as needed.

Within database access, contributors are required to separate the responsibilities of Repositories and Mappers to isolate persistence implementation details from the consuming side. Errors must be consistently converted into a common error model that retains tracking information regarding the location of occurrence and the nature of the operation. Furthermore, contributors must prevent specific application business logic and domain knowledge from leaking into the infrastructure layer, ensuring the design liberates users from direct dependency on particular external libraries.

## Public API

- CSV Data Processing - Robust CSV parsing and serialization supporting header-based or index-based column mappings, character encoding management, and Pydantic data validation.
- Database Persistence and Integration - Database persistence layer featuring SQLAlchemy integration, connection management, transaction handling, schema mapping, and repository patterns for domain entities.
- Filesystem and Archive Utilities - Comprehensive filesystem interactions including file I/O, directory management, recursive file searching, text/JSON/YAML handling, and archive manipulation.
- Subprocess Execution - Subprocess command execution supporting synchronous and background operations with structured results and error handling.
- Domain Infrastructure Services - Business context management encompassing business calendars, market holidays, variable translation, and parameter master data access.
- Core Application Utilities - Application-wide utilities for configuration loading, structured logging, lazy stream processing, and cryptographic hashing.

## License

MIT