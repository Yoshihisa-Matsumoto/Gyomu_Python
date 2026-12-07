# Gyomu Infra

US English | [JP 日本語](README.ja.md)

## Overview

`gyomu-infra` is an infrastructure and utility package that provides core foundational services for the Gyomu ecosystem. Its primary purpose is to centralize interactions with external environments and systems, supplying shared capabilities for filesystem operations, configuration loading, CSV processing, archiving, and database access. 

By consolidating processing logic that depends on external libraries and execution environments, the package decouples upper-level layers from specific infrastructure implementation details. This establishes a standardized foundation for application development, ensuring consistent integration and streamlined resource management across the entire ecosystem.

## Architecture

The package is organized around a set of specialized infrastructure and utility modules that divide responsibilities across data processing, system operations, and domain services. The architecture cleanly separates concerns into dedicated components that collaborate to support the broader Gyomu ecosystem.

Structured data exchange and persistence are managed by dedicated processing modules. The CSV component handles reading, writing, and encoding configurations while integrating with Pydantic for data validation. Meanwhile, the database repository component provides SQLAlchemy-based implementations for domain entities such as market holidays and parameter masters, managing database operations and querying.

System-level operations and file handling are distributed across filesystem, stream, and process components. The filesystem module manages file I/O, directory manipulation, and searching, while the stream component handles lazy single-use streams and byte stream writing. Additionally, the process component supports synchronous and background command execution, returning structured results and managing subprocess errors.

## Installation

Install using uv.

```bash
uv add gyomu-infra
```

## Dependencies

This package is compatible with Pydantic version 2.x, as it is designed assuming Pydantic Version 2. 

For runtime dependencies, the package utilizes Pydantic for schema definition, data validation, and serialization or deserialization. It also uses returns for explicit success and failure expression via Success, Failure, and Result, and SQLAlchemy for database access.

## Development

Contributors must strictly encapsulate third-party APIs and environment-specific implementations within this package to prevent upper layers from directly depending on external libraries and execution details. All input/output operations, side effects, and system-level interactions must be centralized into shared infrastructure features while maintaining a clear separation of concerns across distinct modules such as the file system, database, configurations, and data conversion. Furthermore, database persistence must isolate implementation details from the consuming side through separated responsibilities like repositories and mappers, and externally sourced data should be handled in combination with schema validation whenever necessary.

To preserve the architectural boundary, contributors must never introduce application-specific business logic or domain knowledge into this layer, ensuring that all errors are consistently translated into a common error model that retains traceability for the operation and origin. Implementations must be deliberately structured so that consuming packages remain entirely decoupled from specific external libraries, relying instead on Gyomu's defined interfaces and shared utilities. All contributions must adhere to these structural constraints to maintain a clean, resilient foundation for the entire ecosystem.

## Public API

- CSV Data Processing - Robust CSV parsing and serialization supporting header-based or index-based column mappings, character encoding management, and Pydantic data validation.
- Database Persistence and Integration - Database persistence layer featuring SQLAlchemy integration, connection management, transaction handling, schema mapping, and repository patterns for domain entities.
- Filesystem and Archive Utilities - Comprehensive filesystem interactions including file I/O, directory management, recursive file searching, text/JSON/YAML handling, and archive manipulation.
- Subprocess Execution - Subprocess command execution supporting synchronous and background operations with structured results and error handling.
- Domain Infrastructure Services - Business context management encompassing business calendars, market holidays, variable translation, and parameter master data access.
- Core Application Utilities - Application-wide utilities for configuration loading, structured logging, lazy stream processing, and cryptographic hashing.

## License

MIT