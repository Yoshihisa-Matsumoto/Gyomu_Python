# Gyomu CLI

US English | [JP 日本語](README.ja.md)

## Overview

This package serves as the primary command-line interface for the Gyomu ecosystem, providing a unified execution environment to access core application features seamlessly. 

By accepting user commands, arguments, and options, it constructs the necessary input data required to invoke underlying workflows and business logic. 

This design separates command-line-specific input processing from core application logic, ensuring that all ecosystem capabilities remain accessible through a consistent, reliable interface.

## Architecture

The gyomu-cli package is structured around a core command-line interface application built with Typer. Responsibilities are divided into distinct functional domains that manage user interaction, configuration, and execution workflows across the Gyomu ecosystem. 

The package organizes its capabilities into collaborating components that handle command-line entry points, configure AI and Google routing settings, and orchestrate package analysis and testing. The primary application logic coordinates user-facing commands—such as greeting users and managing environment settings—while directly invoking underlying project operations like code snapshot execution and test runners.

## Installation

Install using uv.

```bash
uv add gyomu-cli
```

## Dependencies

This package relies on pydantic for schema definition, data validation, and serialization. For core operations, it requires gyomu-schema for shared types, gyomu-infra for I/O and infrastructure processing, and gyomu-workflow for snapshot-related tasks. Additionally, it uses gyomu-ai for LLM initialization and routing table construction, and gyomu-ai-compiler to retrieve routing table IDs.

## Development

Contributors must strictly maintain the separation between command-line input processing and core application logic. The command-line interface is exclusively responsible for accepting user input, interpreting commands, arguments, and options, validating input values at the boundary, and constructing type-safe inputs. It must delegate all workflow control, process sequencing, execution conditions, AI model selection, execution, retries, and routing to the appropriate underlying packages without implementing these details internally. Furthermore, direct dependencies on internal implementations are prohibited; all core application features, such as code snapshot execution and test runners, must be invoked solely through defined public interfaces to ensure that application functionality remains entirely independent of the interface package.

The architecture enforces strict dependency management by functioning as a Composition Root, requiring all necessary dependencies to be wired and passed down explicitly via mechanisms such as constructor injection. Contributors must ensure that execution targets and options are handled explicitly to eliminate implicit configurations and unpredictable behaviors, while maintaining consistent and intuitive naming and operational patterns across all commands, arguments, and options. Finally, error handling must cleanly distinguish between standard processing results and execution errors to present necessary information to users alongside appropriate exit statuses, ensuring that interface-specific constraints never leak into lower-level packages.

## Public API

- Command Line Interface - Provides command-line entry points and interactive commands for users
- Package Analysis and Testing - Executes code snapshots and manages package testing workflows
- AI and Routing Configuration - Integrates Google routing and AI configuration settings

## License

MIT