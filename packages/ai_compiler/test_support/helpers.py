from pathlib import Path
from typing import Literal

from gyomu_ai_compiler.pipelines.docstring_update.context.declaration_context import (
    ContextEntry,
    DeclarationInfo,
    DocstringDeclarationContext,
    DocstringParameter,
    DocstringRaise,
    DocstringReturn,
    DocumentableContext,
    ExistingDocstring,
    NonDocumentableContext,
)
from gyomu_ai_compiler.pipelines.docstring_update.context.file_context import (
    DocstringFileContext,
    DocstringRetryOption,
)
from gyomu_ai_compiler.pipelines.docstring_update.schema.ai_plan import (
    DescriptionPlan,
    DocstringUpdateEntry,
    DocstringUpdatePlan,
    ParamActionValue,
    ParamUpdateAction,
    ParamUpdatePlan,
    ParamUpdateReplaceAction,
    RaiseActionValue,
    RaiseUpdateAction,
    RaiseUpdatePlan,
    RaiseUpdateReplaceAction,
    Reasoning,
    ReturnActionValue,
    ReturnUpdateAction,
    ReturnUpdatePlan,
    ReturnUpdateReplaceAction,
    Risk,
    SummaryPlan,
    UpdateAction,
    UpdateDeleteAction,
    UpdatePreserveAction,
    UpdateReplaceAction,
)
from gyomu_ai_compiler.pipelines.llm_context.renderer.architecture import (
    LlmContextArchitectureDirectorySummary,
    LlmContextArchitectureUserData,
)
from gyomu_ai_compiler.pipelines.llm_context.renderer.design_principles import (
    LlmContextDesignPrinciplesUserData,
)
from gyomu_ai_compiler.pipelines.llm_context.renderer.editing_rule import (
    LlmContextEditingRuleUserData,
)
from gyomu_ai_compiler.pipelines.llm_context.renderer.important_constraints import (
    ArchitectureFacts,
    ConstraintsInput,
    DependencyFacts,
    Package,
    PublicApiFacts,
)
from gyomu_ai_compiler.pipelines.llm_context.renderer.overview import (
    LlmContextOverviewUserData,
)
from gyomu_ai_compiler.pipelines.package_concept.context.input import (
    PackageConceptInput,
    PackageDependencyInput,
    PublicApiSymbol,
    PublicSymbolsModule,
    TopDirectory,
)
from gyomu_ai_compiler.pipelines.readme.renderer.architecture import (
    ReadmeArchitectureDirectorySummary,
    ReadmeArchitectureUserData,
)
from gyomu_ai_compiler.pipelines.readme.renderer.dependencies import (
    ReadmeDependenciesDirectorySummary,
    ReadmeDependenciesUserData,
)
from gyomu_ai_compiler.pipelines.readme.renderer.overview import ReadmeOverviewUserData
from gyomu_schema.schemas.concept.directory.concept import DirectoryImportance
from gyomu_schema.schemas.concept.package.analysis import PyProjectAnalysis
from gyomu_schema.schemas.concept.package.concept import CapabilityConcept
from gyomu_schema.schemas.confidence import Confidence
from gyomu_schema.schemas.knowledge.coding_guideline import CodingRule
from gyomu_schema.schemas.knowledge.technical import Compatibility, Dependency
from gyomu_schema.schemas.python.dependency import DependencySummary
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    SourceRelativePath,
)

from packages.schema.test_support.concept_helpers import (
    create_capability_concept,
    create_coding_rule,
    create_py_project_analysis,
)
from packages.schema.test_support.helpers import (
    create_declaration_identity,
    simple_create_declaration_identity,
)


def create_declaration_info(
    name: str = "foo",
    kind: str = "class",
) -> DeclarationInfo:
    return DeclarationInfo(
        name=name,
        kind=kind,
    )


def build_declaration_info_from_declaration_identity(
    identity: DeclarationIdentity, kind: str = "class"
) -> DeclarationInfo:
    return DeclarationInfo(name=identity.symbol_id, kind=kind)


def create_docstring_parameter(
    name: str = "foo",
    sort_order: int = 1,
    type: str | None = None,
    description: str | None = None,
) -> DocstringParameter:
    return DocstringParameter(
        name=name,
        sort_order=sort_order,
        type=type,
        description=description,
    )


def create_docstring_return(
    type: str | None = "str",
    description: str = "return str",
) -> DocstringReturn:
    return DocstringReturn(
        type=type,
        description=description,
    )


def create_docstring_raise(
    type: str = "AiError",
    description: str = "raise Ai Error",
) -> DocstringRaise:
    return DocstringRaise(
        type=type,
        description=description,
    )


def create_existing_docstring(
    summary: str | None = None,
    description: str | None = None,
    parameters: tuple[DocstringParameter, ...] = tuple(),
    returns: DocstringReturn | None = None,
    raises: tuple[DocstringRaise, ...] = tuple(),
) -> ExistingDocstring:
    return ExistingDocstring(
        summary=summary,
        description=description,
        parameters=parameters,
        returns=returns,
        raises=raises,
    )


_default_documentable = DocumentableContext()


def create_nondocumentable_context(
    reason: Literal["generated", "external", "non-documentable-member"] = "external",
) -> NonDocumentableContext:
    return NonDocumentableContext(reason=reason)


def create_context_entry(
    target: DeclarationIdentity = simple_create_declaration_identity(),
    member: DeclarationInfo = create_declaration_info(),
    existing_docstring: ExistingDocstring | None = None,
    children: tuple[ContextEntry, ...] = (),
    documentable: DocumentableContext | NonDocumentableContext = _default_documentable,
) -> ContextEntry:
    return ContextEntry(
        target=target,
        member=member,
        existing_docstring=existing_docstring,
        children=children,
        documentable=documentable,
    )


def create_docstring_declaration_context(
    target: DeclarationIdentity = simple_create_declaration_identity(),
    symbol: DeclarationInfo = create_declaration_info(),
    code: str = "int",
    existing_docstring: ExistingDocstring | None = None,
    dependencies: tuple[DependencySummary, ...] | None = None,
    children: tuple[ContextEntry, ...] = tuple(),
) -> DocstringDeclarationContext:
    return DocstringDeclarationContext(
        target=target,
        symbol=symbol,
        code=code,
        existing_docstring=existing_docstring,
        dependencies=dependencies,
        children=children,
    )


def create_update_replace_action(
    type: Literal["replace"] = "replace",
    value: str = "replace",
) -> UpdateReplaceAction:
    return UpdateReplaceAction(
        type=type,
        value=value,
    )


_preserve_action = UpdatePreserveAction()


def create_return_update_plan(
    action: ReturnUpdateAction = _preserve_action,
    confidence: Confidence = 1,
) -> ReturnUpdatePlan:
    return ReturnUpdatePlan(
        action=action,
        confidence=confidence,
    )


def create_raise_update_plan(
    action: RaiseUpdateAction = _preserve_action,
    confidence: Confidence = 1,
    error_type: str = "AiError",
) -> RaiseUpdatePlan:
    return RaiseUpdatePlan(
        action=action,
        confidence=confidence,
        error_type=error_type,
    )


def create_param_update_plan(
    name: str = "param1",
    sort_order: int = 1,
    action: ParamUpdateAction = _preserve_action,
    confidence: Confidence = 1,
) -> ParamUpdatePlan:
    return ParamUpdatePlan(
        name=name,
        sort_order=sort_order,
        action=action,
        confidence=confidence,
    )


def create_description_plan(
    action: UpdateAction = _preserve_action,
    confidence: Confidence = 1,
) -> DescriptionPlan:
    return DescriptionPlan(
        action=action,
        confidence=confidence,
    )


def create_summary_plan(
    action: UpdateAction = _preserve_action,
    confidence: Confidence = 1,
) -> SummaryPlan:
    return SummaryPlan(
        action=action,
        confidence=confidence,
    )


def create_reasoning(
    summary: str = "summary",
    param_mapping: str = "parameter_mapping",
    return_mapping: str = "return_mapping",
) -> Reasoning:
    return Reasoning(
        summary=summary,
        param_mapping=param_mapping,
        return_mapping=return_mapping,
    )


def create_risk(
    has_human_conflict: bool = False,
    risk_level: Literal["low", "medium", "high"] = "low",
) -> Risk:
    return Risk(
        has_human_conflict=has_human_conflict,
        risk_level=risk_level,
    )


_default_reasoning = create_reasoning()
_default_risk = create_risk()
_default_return = create_return_update_plan()
_default_description = create_description_plan()
_default_summary = create_summary_plan()


def create_docstring_update_entry(
    identity: DeclarationIdentity = simple_create_declaration_identity(),
    summary: SummaryPlan = _default_summary,
    description: DescriptionPlan | None = _default_description,
    params: tuple[ParamUpdatePlan, ...] = tuple(),
    raises: tuple[RaiseUpdatePlan, ...] = tuple(),
    returns: ReturnUpdatePlan | None = _default_return,
    reasoning: Reasoning = _default_reasoning,
    risk: Risk = _default_risk,
) -> DocstringUpdateEntry:
    return DocstringUpdateEntry(
        identity=identity,
        summary=summary,
        description=description,
        params=params,
        raises=raises,
        returns=returns,
        reasoning=reasoning,
        risk=risk,
    )


def create_docstring_update_plan(
    entries: tuple[DocstringUpdateEntry, ...] = (create_docstring_update_entry(),),
) -> DocstringUpdatePlan:
    return DocstringUpdatePlan(
        entries=entries,
    )


def create_docstring_file_context(
    project_name: str = "test_project",
    source_relative_path: SourceRelativePath = SourceRelativePath(Path("test.py")),
    symbols: tuple[DocstringDeclarationContext, ...] = (
        create_docstring_declaration_context(),
    ),
    retry: DocstringRetryOption | None = None,
) -> DocstringFileContext:
    return DocstringFileContext(
        project_name=project_name,
        source_relative_path=source_relative_path,
        symbols=symbols,
        retry=retry,
    )


def create_readme_overview_user_data(
    mission: str = "test",
    concept_summary: str = "test",
) -> ReadmeOverviewUserData:
    return ReadmeOverviewUserData(
        mission=mission,
        concept_summary=concept_summary,
    )


def create_llm_context_editing_rule_user_data(
    rules: tuple[CodingRule, ...] = (create_coding_rule(),),
    forbidden: tuple[str, ...] = ("test",),
) -> LlmContextEditingRuleUserData:
    return LlmContextEditingRuleUserData(
        rules=rules,
        forbidden=forbidden,
    )


def create_llm_context_design_principles_user_data(
    policies: tuple[str, ...] = (),
    constraints: tuple[str, ...] = (),
    rationale: tuple[str, ...] = (),
) -> LlmContextDesignPrinciplesUserData:
    return LlmContextDesignPrinciplesUserData(
        policies=policies,
        constraints=constraints,
        rationale=rationale,
    )


def create_documentable_context(
    documentable: Literal[True] = True,
) -> DocumentableContext:
    return DocumentableContext(
        documentable=documentable,
    )


def create_non_documentable_context(
    reason: Literal["generated", "external", "non-documentable-member"] = "generated",
    documentable: Literal[False] = False,
) -> NonDocumentableContext:
    return NonDocumentableContext(
        reason=reason,
        documentable=documentable,
    )


def create_readme_architecture_directory_summary(
    path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    summary: str = "test",
    responsibilities: list[str] = ["test"],
    relationships: list[str] = ["test"],
) -> ReadmeArchitectureDirectorySummary:
    return ReadmeArchitectureDirectorySummary(
        path=path,
        summary=summary,
        responsibilities=responsibilities,
        relationships=relationships,
    )


def create_readme_architecture_user_data(
    concept_summary: str = "test_project",
    responsibilities: list[str] = ["test_project"],
    capabilities: list[CapabilityConcept] = [create_capability_concept()],
    directories: list[ReadmeArchitectureDirectorySummary] = [
        create_readme_architecture_directory_summary()
    ],
) -> ReadmeArchitectureUserData:
    return ReadmeArchitectureUserData(
        concept_summary=concept_summary,
        responsibilities=responsibilities,
        capabilities=capabilities,
        directories=directories,
    )


def create_llm_context_overview_user_data(
    mission: str = "test",
    concept_summary: str = "test",
) -> LlmContextOverviewUserData:
    return LlmContextOverviewUserData(
        mission=mission,
        concept_summary=concept_summary,
    )


def create_llm_context_architecture_directory_summary(
    path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    summary: str = "test",
    responsibilities: list[str] = ["test"],
    relationships: list[str] = ["test"],
) -> LlmContextArchitectureDirectorySummary:
    return LlmContextArchitectureDirectorySummary(
        path=path,
        summary=summary,
        responsibilities=responsibilities,
        relationships=relationships,
    )


def create_llm_context_architecture_user_data(
    directories: list[LlmContextArchitectureDirectorySummary] = [
        create_llm_context_architecture_directory_summary()
    ],
) -> LlmContextArchitectureUserData:
    return LlmContextArchitectureUserData(
        directories=directories,
    )


def create_public_api_symbol(
    name: str = "test",
    summary: str = "test",
) -> PublicApiSymbol:
    return PublicApiSymbol(
        name=name,
        summary=summary,
    )


def create_public_symbols_module(
    module: str = "test_project",
    symbols: tuple[PublicApiSymbol, ...] = (),
) -> PublicSymbolsModule:
    return PublicSymbolsModule(
        module=module,
        symbols=symbols,
    )


def create_top_directory(
    path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    importance: DirectoryImportance = DirectoryImportance.CORE,
    summary: str = "test_project",
    responsibilities: tuple[str, ...] = (),
) -> TopDirectory:
    return TopDirectory(
        path=path,
        importance=importance,
        summary=summary,
        responsibilities=responsibilities,
    )


def create_package_dependency_input(
    package_name: str = "test_project",
    version: str = "test_project",
) -> PackageDependencyInput:
    return PackageDependencyInput(
        package_name=package_name,
        version=version,
    )


def create_package_concept_input(
    package: PyProjectAnalysis = create_py_project_analysis(),
    top_directories: tuple[TopDirectory, ...] = (),
    public_symbols: tuple[PublicSymbolsModule, ...] = (),
    dependencies: tuple[PackageDependencyInput, ...] = (),
) -> PackageConceptInput:
    return PackageConceptInput(
        package=package,
        top_directories=top_directories,
        public_symbols=public_symbols,
        dependencies=dependencies,
    )


def create_docstring_retry_option(
    attempt: int = 1,
    missing_identity: tuple[DeclarationIdentity, ...] = (
        create_declaration_identity(),
    ),
) -> DocstringRetryOption:
    return DocstringRetryOption(
        attempt=attempt,
        missing_identity=missing_identity,
    )


def create_package(
    responsibilities: list[str] = ["test"],
    capabilities: list[CapabilityConcept] = [create_capability_concept()],
) -> Package:
    return Package(
        responsibilities=responsibilities,
        capabilities=capabilities,
    )


def create_dependency_facts(
    runtime_dependencies: list[str] = ["test_project"],
) -> DependencyFacts:
    return DependencyFacts(
        runtime_dependencies=runtime_dependencies,
    )


def create_public_api_facts(
    exported_symbol_count: int = 1,
) -> PublicApiFacts:
    return PublicApiFacts(
        exported_symbol_count=exported_symbol_count,
    )


def create_architecture_facts(
    directory: str = "test_project",
    responsibilities: list[str] = ["test_project"],
    relationships: list[str] = ["test_project"],
    design_decisions: list[str] = ["test_project"],
) -> ArchitectureFacts:
    return ArchitectureFacts(
        directory=directory,
        responsibilities=responsibilities,
        relationships=relationships,
        design_decisions=design_decisions,
    )


def create_constraints_input(
    human_constraints: tuple[str, ...] = (),
    package_facts: Package = create_package(),
    dependency_facts: DependencyFacts = create_dependency_facts(),
    public_api_facts: PublicApiFacts = create_public_api_facts(),
    architecture_facts: list[ArchitectureFacts] = [create_architecture_facts()],
) -> ConstraintsInput:
    return ConstraintsInput(
        human_constraints=human_constraints,
        package_facts=package_facts,
        dependency_facts=dependency_facts,
        public_api_facts=public_api_facts,
        architecture_facts=architecture_facts,
    )


def create_update_preserve_action(
    type: Literal["preserve"] = "preserve",
) -> UpdatePreserveAction:
    return UpdatePreserveAction(
        type=type,
    )


def create_update_delete_action(
    type: Literal["delete"] = "delete",
) -> UpdateDeleteAction:
    return UpdateDeleteAction(
        type=type,
    )


def create_param_action_value(
    type: str | None = "test_project",
    description: str | None = "test_project",
) -> ParamActionValue:
    return ParamActionValue(
        type=type,
        description=description,
    )


def create_param_update_replace_action(
    type: Literal["replace"] = "replace",
    value: ParamActionValue = create_param_action_value(),
) -> ParamUpdateReplaceAction:
    return ParamUpdateReplaceAction(
        type=type,
        value=value,
    )


def create_raise_action_value(
    error_type: str = "test_project",
    description: str | None = "test_project",
) -> RaiseActionValue:
    return RaiseActionValue(
        error_type=error_type,
        description=description,
    )


def create_raise_update_replace_action(
    type: Literal["replace"] = "replace",
    value: RaiseActionValue = create_raise_action_value(),
) -> RaiseUpdateReplaceAction:
    return RaiseUpdateReplaceAction(
        type=type,
        value=value,
    )


def create_return_action_value(
    return_type: str | None = "test_project",
    description: str | None = "test_project",
) -> ReturnActionValue:
    return ReturnActionValue(
        return_type=return_type,
        description=description,
    )


def create_return_update_replace_action(
    type: Literal["replace"] = "replace",
    value: ReturnActionValue = create_return_action_value(),
) -> ReturnUpdateReplaceAction:
    return ReturnUpdateReplaceAction(
        type=type,
        value=value,
    )


def create_readme_dependencies_directory_summary(
    path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    summary: str = "test_project",
    responsibilities: list[str] = ["test_project"],
    relationships: list[str] = ["test_project"],
) -> ReadmeDependenciesDirectorySummary:
    return ReadmeDependenciesDirectorySummary(
        path=path,
        summary=summary,
        responsibilities=responsibilities,
        relationships=relationships,
    )


def create_readme_dependencies_user_data(
    dependencies: tuple[Dependency, ...] = (),
    compatibility: tuple[Compatibility, ...] = (),
) -> ReadmeDependenciesUserData:
    return ReadmeDependenciesUserData(
        dependencies=dependencies,
        compatibility=compatibility,
    )
