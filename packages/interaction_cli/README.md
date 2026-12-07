# Gyomu Interaction CLI

US English | [JP 日本語](README.ja.md)

## Overview

The package provides a foundational command-line interface for managing user interactions. Its primary purpose is to execute direct inputs, selections, confirmations, and document editing sessions within a unified architecture. 

By centralizing execution control and separating distinct interaction modes, the software abstracts low-level CLI inputs and external editor integrations. This ensures that higher-level processes remain independent of specific input libraries while delivering a consistent and cohesive user experience across the command-line environment.

## Architecture

The package is organized around a centralized execution model that coordinates command-line interface interactions and document editing workflows. Responsibilities are divided between core CLI interaction handling and external text editor configuration management.

The core package directory houses the primary execution components responsible for managing user input modes, such as confirmations, direct interaction loops, and selection requests. It serves as the orchestrator for all command-line workflows and user communication.

The editor sub-package supports these workflows by defining configuration models and default presets for external text editors. It collaborates with the core interaction layer by supplying the necessary settings and configuration structures required to successfully manage temporary document creation and external editing sessions.

## Installation

Install using uv.

```bash
uv add gyomu-interaction-cli
```

## Dependencies

This package relies on several runtime dependencies to provide its core functionality. The `returns` package is used for explicit success and failure representations via Success, Failure, and Result. Schema definitions and common types are stored using `gyomu-schema`, while `gyomu-infra` handles general foundational processes such as I/O. Additionally, `questionary` is utilized for the command-line interface user experience.

## Development

To maintain architectural integrity, all user interactions—such as direct input, selection, confirmation, and document editing—must be treated as distinct interactions governed by well-defined contracts. Contributors must encapsulate these execution processes within dedicated modules, ensuring that interactions return standardized results while properly distinguishing user cancellations and interruptions from normal input. Furthermore, external editor integrations must rely strictly on abstract contracts rather than concrete implementations, preventing implementation details from leaking into the core logic.

Execution control is centralized through the Executor pattern, which decouples the interaction requests from their specific command-line execution details. This separation ensures that upper-layer business logic remains completely independent of CLI-specific libraries and editor launch mechanisms. When extending or modifying the interface, contributors are required to preserve the established contracts and the unified responsibilities of the Executor, ensuring that all public interfaces and data models remain explicitly defined and type-safe.

## Public API

- CLI Interaction Handling - Execute interactive prompt loops, confirmations, and selection requests for users.
- Document Editing Sessions - Manage temporary document creation and external text editor sessions for content editing.
- Interaction Coordination - Coordinate different interaction modes and requests through a centralized executor.
- Editor Configuration - Provide configuration models and default presets for external text editors.

## License

MIT