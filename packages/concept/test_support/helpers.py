from collections.abc import Mapping
from difflib import unified_diff
from pathlib import Path
from typing import Literal

from gyomu_concept.directory.types import BuildResult, BuildRootResult
from gyomu_concept.document.builder.bullet_list import (
    GeneratedBulletList,
    GeneratedBulletListItem,
)
from gyomu_concept.document.models import BinaryRenderedDocument, TextRenderedDocument
from gyomu_concept.error.concept import ConceptError, ConceptPhase
from gyomu_concept.error.document import DocumentBuilderError, DocumentBuildPhase
from gyomu_concept.package.analysis import AggregateFileAndDirectories
from gyomu_concept.readme.definition import ReadmeMarkdownRendererOption
from gyomu_python_analysis.analysis.initialize import initialize_project_context
from gyomu_python_analysis.analysis.workspace import initialize_workspace_context
from gyomu_python_analysis.project.context import (
    ProjectContext,
    PyProjectConfig,
    WorkspaceProject,
)
from gyomu_python_analysis.project.workspace import (
    WorkspaceContext,
    WorkspaceRoot,
    WorkspaceRootKind,
)
from gyomu_schema.schemas.concept.directory.concept import DirectoryConcept
from gyomu_schema.schemas.concept.file_summary import FileSummary
from gyomu_schema.schemas.concept.package.analysis import DirectoryAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
)
from gyomu_schema.schemas.types import FullPath

from packages.python_analysis.test_support.helpers import (
    create_py_project_config,
    create_workspace_root,
)
from packages.schema.test_support.concept_helpers import (
    create_directory_concept,
)
from packages.schema.test_support.python_helpers import create_declaration_identity

FIXTURES_ROOT = FullPath(Path(__file__).parent / "fixtures")


def assert_text_file_equals(
    root_path: Path, source_path: Path, expected_path: Path
) -> None:
    actual_path = root_path / source_path
    expected_path = root_path / expected_path
    actual = actual_path.read_text(encoding="utf-8")
    expected = expected_path.read_text(encoding="utf-8")

    diff = "".join(
        unified_diff(
            expected.splitlines(keepends=True),
            actual.splitlines(keepends=True),
            fromfile=str(expected_path),
            tofile=str(actual_path),
        )
    )

    assert actual == expected, f"\n{diff}"


def _create_directory_project_context() -> ProjectContext:
    return initialize_project_context(
        project_root=FIXTURES_ROOT / "directory",
        source_root=ProjectRelativePath(Path("src")),
    ).unwrap()


def build_workspace_context(
    config: PyProjectConfig = create_py_project_config(),  # noqa: B008
    projects: tuple[WorkspaceProject, ...] = tuple(),
    path: FullPath = FullPath(Path("/tmp")),  # noqa: B008
) -> WorkspaceContext:
    workspace_root = WorkspaceRoot(path=path, kind=WorkspaceRootKind.UV_WORKSPACE)
    return WorkspaceContext(
        workspace_root=workspace_root, config=config, projects=projects
    )


def build_monorepo_workspace_context() -> WorkspaceContext:
    root = create_workspace_root(path=FIXTURES_ROOT / "monorepo")
    return initialize_workspace_context(root=root).unwrap()


def build_monorepo_project_context(project_name: str) -> ProjectContext:
    return initialize_project_context(
        project_root=FIXTURES_ROOT / "monorepo" / "packages" / project_name,
        source_root=ProjectRelativePath(Path("src")),
    ).unwrap()


def create_document_builder_error(
    message: str = "test",
    phase: DocumentBuildPhase = "context-build",
    package_name: str | None = "test",
    file_path: Path | None = None,
    section_id: str | None = "test",
    details: Mapping[str, object] | None = None,
) -> DocumentBuilderError:
    return DocumentBuilderError(
        message=message,
        phase=phase,
        package_name=package_name,
        file_path=file_path,
        section_id=section_id,
        details=details,
    )


def create_build_result(
    concept: DirectoryConcept = create_directory_concept(),
    changed: bool = False,
) -> BuildResult:
    return BuildResult(
        concept=concept,
        changed=changed,
    )


def create_build_root_result(
    concepts: tuple[DirectoryConcept, ...] = (),
    changed: bool = False,
) -> BuildRootResult:
    return BuildRootResult(
        concepts=concepts,
        changed=changed,
    )


def create_aggregate_file_and_directories(
    files: dict[ProjectRelativePath, FileSummary] = {},
    dirs: dict[ProjectRelativePath, DirectoryAnalysis] = {},
) -> AggregateFileAndDirectories:
    return AggregateFileAndDirectories(
        files=files,
        dirs=dirs,
    )


def create_concept_error(
    message: str = "test",
    package_name: str = "test",
    file_path: Path = Path("src"),
    phase: ConceptPhase = "concept-build",
    identity: DeclarationIdentity | None = create_declaration_identity(),
    details: Mapping[str, object] | None = None,
) -> ConceptError:
    return ConceptError(
        message=message,
        package_name=package_name,
        file_path=file_path,
        phase=phase,
        identity=identity,
        details=details,
    )


def create_readme_markdown_renderer_option(
    need_link: bool | None = False,
) -> ReadmeMarkdownRendererOption:
    return ReadmeMarkdownRendererOption(
        need_link=need_link,
    )


def create_generated_bullet_list_item(
    text: str = "test",
    children: tuple[GeneratedBulletListItem, ...] | None = (),
) -> GeneratedBulletListItem:
    return GeneratedBulletListItem(
        text=text,
        children=children,
    )


def create_generated_bullet_list(
    kind: Literal["bullet-list"] = "bullet-list",
    items: tuple[GeneratedBulletListItem, ...] = (),
) -> GeneratedBulletList:
    return GeneratedBulletList(
        kind=kind,
        items=items,
    )


def create_text_rendered_document(
    content: str = "test",
    type: Literal["text"] = "text",
) -> TextRenderedDocument:
    return TextRenderedDocument(
        content=content,
        type=type,
    )


def create_binary_rendered_document(
    content: bytes = b"",
    type: Literal["binary"] = "binary",
) -> BinaryRenderedDocument:
    return BinaryRenderedDocument(
        content=content,
        type=type,
    )
