# Gyomu Facts

US English | [JP 日本語](README.ja.md)

## Overview

The package structures and manages project facts to provide a type-safe, consistent foundation for referencing development contexts. Its primary purpose is to treat package details and configurations as unified facts, enabling upper-layer processes to access and utilize this information seamlessly. 

Additionally, the software incorporates package analysis to structure foundational data and directory ranking to evaluate the relative importance of specific directories. By implementing flexible selection strategies, including top-score and importance-based options, it effectively analyzes and prioritizes complex software package structures.

## Architecture

The `gyomu-facts` package is organized to separate core analytical responsibilities from selection and ranking logic. At its architectural core, the package evaluates repository contents through dedicated fact analysis and directory ranking mechanisms. 

Responsibilities are divided between package evaluation routines and configurable selection strategies. The primary components collaborate to assess package structures by applying top-score and importance-based metrics. Through this design, the core analysis engine leverages directory selection options and scoring logic to systematically rank and prioritize package contents.

## Installation

Install using uv.

```bash
uv add gyomu-facts
```

## Dependencies

This package requires the runtime dependencies `returns` for explicit success and failure representation using Success, Failure, and Result, and `gyomu-schema` to serve as a repository for schemas and common types. Additionally, it relies on `gyomu-infra` for general infrastructure processes such as I/O, and `gyomu-python-analysis` for Python analysis tasks.

## Development

To achieve a flexible architecture for package evaluation, contributors must strictly decouple Fact definitions from their retrieval mechanisms. Fact models must be defined declaratively and in a type-safe manner, ensuring that consumers never rely on implicit type conversions or implementation details of how facts are retrieved. Related facts should be grouped into type-safe collections to allow upper-layer processing to consume development contexts consistently. Furthermore, the architecture must remain extensible: introducing new kinds of facts must never require unnecessary modifications from existing fact consumers.

When implementing package analysis and directory ranking, contributors must respect clear boundaries of responsibility. Package Analysis is strictly responsible for structuring facts obtained from source code and project configurations, while Directory Ranking evaluates directory importance based on predefined criteria, supporting flexible directory selection strategies using top-score and importance metrics. Contributors must ensure a clean separation between the low-level retrieval of facts and the upper-layer analytical and decision-making processes that utilize them.

## Public API

- Package Analysis - Analyze package facts and structure to evaluate repository contents.
- Directory Ranking - Rank and score directories based on specific strategies and importance levels.
- Directory Selection - Configure top-score or importance-based selection options for analysis.

## License

MIT