# Gyomu Config

US English | [JP 日本語](README.ja.md)

## Overview

The package delivers a foundational infrastructure for acquiring, saving, and managing configuration data across applications in a consistent manner. By abstracting access to retrieval and storage locations, it prevents upper-level processes from depending directly on concrete file system implementations. 

The software supports flexible file-based retrieval, multi-path merging strategies, and state-validated caching. It coordinates configuration requests, path resolution, and Pydantic-based model validation to deliver structured and efficient configuration handling while ensuring Gyomu-specific settings are managed seamlessly through a unified system.

## Architecture

The gyomu-config package is organized around a centralized manager that coordinates configuration retrieval, caching, and merging strategies. Responsibilities are divided across specialized components that handle file operations, path resolution, and model validation.

At the core, the package relies on dedicated modules for file operations and caching. The file management component handles existence checks, persistence, and complex multi-path loading, while an internal sub-component manages single-configuration retrieval for optional and mandatory paths. The caching component implements validation protocols and maintains cache entries using file metadata such as modification times and sizes to ensure efficient retrieval.

Additionally, a framework-specific component resolves configuration paths and loads sections into validated Pydantic models. Together, these collaborating components process extensible request definitions and merge policies to deliver structured and efficient configuration handling across single and multi-path sources.

## Installation

Install using uv.

```bash
uv add gyomu-config
```

## Dependencies

This package relies on several runtime dependencies for its core functionality. The `returns` package is used for explicit success and failure representation via Success, Failure, and Result types. Additionally, `gyomu-schema` serves as the repository for schemas and common types, while `gyomu-infra` is utilized for general infrastructure processing, including I/O operations.

## Development

Contributors must strictly maintain the separation between high-level configuration consumers and low-level storage implementations. All interactions for retrieving and saving configurations must exclusively flow through defined requests and management interfaces, ensuring that upper-layer processes remain completely decoupled from concrete mechanisms like the file system. File-based operations must be encapsulated entirely as internal implementation details of the common configuration management foundation. Furthermore, Gyomu-specific configurations must be handled with a clean separation from the generalized configuration management mechanisms, preventing domain-specific logic from leaking into the core infrastructure.

To ensure long-term extensibility and system stability, contributors are required to design data models that are as type-safe and explicit as possible. The architecture must accommodate the addition of new retrieval and saving methods without forcing unnecessary changes upon existing consumers, thereby minimizing downstream impact when internal implementation details are modified. Similarly, caching mechanisms must be strictly abstracted to prevent implementation details from being exposed to the utilizing side, maintaining a clear boundary of responsibility between configuration persistence and state caching.

## Public API

- Configuration Management - Orchestrates configuration retrieval, caching mechanisms, and merging strategies through a centralized manager.
- File Operations and Resolution - Supports file-based configuration retrieval, path resolution, persistence, and complex multi-path loading.
- Caching and Validation - Implements caching strategies and validation protocols based on file states, modification times, and sizes.
- Configuration Request and Merging - Defines extensible request models, merge policies, and extraction protocols for combining multiple configuration sources.
- Framework Integration - Resolves framework-specific configuration paths and validates configuration sections into Pydantic models.

## License

MIT