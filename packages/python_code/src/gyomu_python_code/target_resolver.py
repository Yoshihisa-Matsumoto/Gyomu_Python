from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath
from returns.result import Failure, Result, Success

from gyomu_python_code.error.target_resolve import PythonCodeTargetResolveError
from gyomu_python_code.models import PythonCodeTarget, PythonFileCodeTargetCollection


def resolve_python_code_targets(
    target_identities: tuple[DeclarationIdentity, ...],
    project_context: ProjectContext,
    file_path: ProjectRelativePath,
) -> Result[PythonFileCodeTargetCollection, PythonCodeTargetResolveError]:
    file_full_path = project_context.project_root / file_path
    invalid_identities: list[DeclarationIdentity] = []
    targets: list[PythonCodeTarget] = []
    if not file_full_path.exists():
        for identity in target_identities:
            if not identity.is_top_level():
                invalid_identities.append(identity)
            else:
                targets.append(
                    PythonCodeTarget(target_identity=identity, existing_location=None)
                )
        if invalid_identities:
            return Failure(
                PythonCodeTargetResolveError(
                    "for new file creation, all targets must be top-level",
                    file_path=file_path,
                    invalid_target_identities=tuple(invalid_identities),
                )
            )
        return Success(
            PythonFileCodeTargetCollection(
                file_path=file_path,
                file_analysis_context=None,
                targets=tuple(targets),
            )
        )

    load_result = load_file_analysis_context(
        context=project_context, file_path=file_path
    )
    if isinstance(load_result, Failure):
        return load_result.alt(
            lambda error: PythonCodeTargetResolveError(
                "fail to analyze file", file_path=file_path
            ).chain(error)
        )

    file_analysis_context = load_result.unwrap()

    for identity in target_identities:
        parent_identity = identity.get_parent()
        if parent_identity is not None:
            parent_analysis = file_analysis_context.metadata.symbols.get(
                parent_identity, None
            )
            if parent_analysis is None:
                invalid_identities.append(identity)
                continue

        target_analysis = file_analysis_context.metadata.symbols.get(identity, None)
        targets.append(
            PythonCodeTarget(
                target_identity=identity,
                existing_location=target_analysis.location
                if target_analysis is not None
                else None,
            )
        )
    if invalid_identities:
        return Failure(
            PythonCodeTargetResolveError(
                "parent identity must exist",
                file_path=file_path,
                invalid_target_identities=tuple(invalid_identities),
            )
        )
    return Success(
        PythonFileCodeTargetCollection(
            file_path=file_path,
            file_analysis_context=file_analysis_context,
            targets=tuple(targets),
        )
    )
