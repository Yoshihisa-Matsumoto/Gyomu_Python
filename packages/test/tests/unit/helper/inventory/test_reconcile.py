from pathlib import Path

from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.schemas.python.types import ProjectRelativePath, SymbolId
from gyomu_schema.schemas.testing.helper import (
    ExistingHelperInventoryItem,
    HelperFileInventory,
    HelperInventoryItem,
)
from gyomu_schema.utility.fromatting import format_object
from gyomu_test.helper.inventory.existing import collect_existing_helper_inventory
from gyomu_test.helper.inventory.expected import collect_model_helper_inventory
from gyomu_test.helper.inventory.reconcile import _normalize_python_tokens, reconcile
from pytest_mock import MockerFixture
from returns.result import Success

from packages.test.tests.unit.helper.helpers import get_project_context


class TestNormalizePythonTokens:
    def test_same_function(self) -> None:
        source = """\
def create_product(product_id: int) -> Product:
    return Product(product_id=product_id)
"""
        result = _normalize_python_tokens(source)

        assert result == _normalize_python_tokens(source)

    def test_ignore_line_breaks_and_whitespace(self) -> None:
        source = """\
def create_product(product_id: int) -> Product:
    return Product(product_id=product_id)
"""
        formatted_source = """\
def create_product(
    product_id: int,
) -> Product:
    return Product(
        product_id=product_id,
    )
"""
        assert _normalize_python_tokens(source) == (
            _normalize_python_tokens(formatted_source)
        )

    def test_ignore_comments(self) -> None:
        source = """\
def create_product(product_id: int) -> Product:
    return Product(product_id=product_id)
"""
        commented_source = """\
def create_product(  # Create a product
    product_id: int,
) -> Product:
    return Product(
        product_id=product_id,  # Pass the identifier
    )
"""
        assert _normalize_python_tokens(source) == (
            _normalize_python_tokens(commented_source)
        )

    def test_string_literal_content_is_significant(self) -> None:
        source = """\
def create_product() -> Product:
    return Product(name="hello world")
"""
        changed_source = """\
def create_product() -> Product:
    return Product(name="helloworld")
"""
        assert _normalize_python_tokens(source) != (
            _normalize_python_tokens(changed_source)
        )

    def test_parameter_name_is_significant(self) -> None:
        source = """\
def create_product(product_id: int) -> Product:
    return Product(product_id=product_id)
"""
        changed_source = """\
def create_product(id: int) -> Product:
    return Product(product_id=id)
"""
        assert _normalize_python_tokens(source) != (
            _normalize_python_tokens(changed_source)
        )

    def test_parameter_type_is_significant(self) -> None:
        source = """\
def create_product(product_id: int) -> Product:
    return Product(product_id=product_id)
"""
        changed_source = """\
def create_product(product_id: str) -> Product:
    return Product(product_id=product_id)
"""
        assert _normalize_python_tokens(source) != (
            _normalize_python_tokens(changed_source)
        )

    def test_default_value_is_significant(self) -> None:
        source = """\
def create_product(product_id: int = 1) -> Product:
    return Product(product_id=product_id)
"""
        changed_source = """\
def create_product(product_id: int = 2) -> Product:
    return Product(product_id=product_id)
"""
        assert _normalize_python_tokens(source) != (
            _normalize_python_tokens(changed_source)
        )

    def test_nested_call_arguments_are_significant(self) -> None:
        source = """\
def create_local_dependency_analysis(id: str) -> DependencyAnalysis:
    return DependencyAnalysis(
        source=create_declaration_identity(id),
        target=LocalFileDependency(symbol_id=SymbolId(id)),
    )
"""
        changed_source = """\
def create_local_dependency_analysis(id: str) -> DependencyAnalysis:
    return DependencyAnalysis(
        source=create_declaration_identity(id),
        target=LocalFileDependency(symbol_id=SymbolId("other")),
    )
"""
        assert _normalize_python_tokens(source) != (
            _normalize_python_tokens(changed_source)
        )

    def test_return_type_is_significant(self) -> None:
        source = """\
def create_product(product_id: int) -> Product:
    return Product(product_id=product_id)
"""
        changed_source = """\
def create_product(product_id: int) -> ProductSummary:
    return Product(product_id=product_id)
"""
        assert _normalize_python_tokens(source) != (
            _normalize_python_tokens(changed_source)
        )

    def test_ignore_trailing_commas_in_nested_calls(self) -> None:
        source = """\
    def create_model_defaults(
        models: tuple[ModelDefault, ...] = (create_model_default(),),
    ) -> ModelDefaults:
        return ModelDefaults(models=models)
    """
        formatted_source = """\
    def create_model_defaults(
        models: tuple[ModelDefault, ...] = (
            create_model_default(),
        ),
    ) -> ModelDefaults:
        return ModelDefaults(
            models=models,
        )
    """
        assert _normalize_python_tokens(source) == (
            _normalize_python_tokens(formatted_source)
        )


def find_expected_inventory(
    expected: tuple[HelperInventoryItem, ...], symbol_id: str
) -> HelperInventoryItem:
    return next(
        inventory
        for inventory in expected
        if inventory.target_identity.symbol_id == SymbolId(symbol_id)
    )


def find_existing_inventory(
    existing: tuple[HelperFileInventory, ...], symbol_id: str
) -> ExistingHelperInventoryItem:
    target_inventory: ExistingHelperInventoryItem | None = None
    for file in existing:
        target_inventory = next(
            (
                inventory
                for inventory in file.items
                if inventory.target_identity.symbol_id == SymbolId(symbol_id)
            ),
            None,
        )
        if target_inventory is not None:
            return target_inventory

    assert target_inventory is not None
    return target_inventory


class TestReconcile:
    def test_from_fixture(
        self, workspace_context: WorkspaceContext, mocker: MockerFixture
    ) -> None:
        project_context = get_project_context(workspace_context, "project-b")
        expected_result = collect_model_helper_inventory(
            project_context, workspace_context
        )

        assert isinstance(expected_result, Success)
        expected = expected_result.unwrap()

        file = ProjectRelativePath(Path("test_support/helpers.py"))
        file2 = ProjectRelativePath(Path("test_support/another_helpers.py"))
        mocker.patch(
            "gyomu_test.helper.inventory.existing.get_helper_file_paths",
            return_value=Success((file, file2)),
        )
        existing_result = collect_existing_helper_inventory(
            workspace_context=workspace_context,
            target_project=project_context,
        )
        assert isinstance(existing_result, Success)
        existing = existing_result.unwrap()

        reconcile_result = reconcile(existing=existing, expected=expected)

        print(format_object(reconcile_result, depth=4))

        assert len(reconcile_result.create) == 5
        assert len(reconcile_result.update) == 1
        assert len(reconcile_result.unchanged) == 4
        assert len(reconcile_result.delete_candidates) == 1

        expected_create_records = (
            find_expected_inventory(
                expected=expected,
                symbol_id="project_b.models::CsvIoOptions",
            ),
            find_expected_inventory(
                expected=expected, symbol_id="project_b.inheritance::AnotherBase"
            ),
            find_expected_inventory(
                expected=expected,
                symbol_id="project_b.inheritance::ProductAudit",
            ),
            find_expected_inventory(
                expected=expected,
                symbol_id="project_b.inheritance::AuditedProduct",
            ),
            find_expected_inventory(
                expected=expected,
                symbol_id="project_b.inheritance::MultipleProduct",
            ),
        )
        expected_created = list(
            item.target_identity.symbol_id for item in expected_create_records
        ).sort()
        existing_created = list(
            item.target_identity.symbol_id for item in reconcile_result.create
        ).sort()
        assert existing_created == expected_created

        existing_unchanged_records = (
            find_existing_inventory(
                existing=existing,
                symbol_id="project_b.models::ProductBaseModel",
            ),
            find_existing_inventory(
                existing=existing,
                symbol_id="project_b.models::ProductSummary",
            ),
            find_existing_inventory(
                existing=existing,
                symbol_id="project_b.models::CompositeProduct",
            ),
            find_existing_inventory(
                existing=existing,
                symbol_id="project_b.error::TestingError",
            ),
        )
        existing_unchanged = list(
            item.target_identity.symbol_id for item in existing_unchanged_records
        ).sort()
        expected_unchanged = list(
            item.target_identity.symbol_id for item in reconcile_result.unchanged
        ).sort()
        assert existing_unchanged == expected_unchanged

        assert reconcile_result.delete_candidates == (
            find_existing_inventory(
                existing=existing,
                symbol_id="project_b.non_models::NonHelper",
            ),
        )
        assert reconcile_result.update[0].expected == find_expected_inventory(
            expected=expected, symbol_id="project_b.models::ProductModel"
        )
        assert reconcile_result.update[0].existing == find_existing_inventory(
            existing=existing, symbol_id="project_b.models::ProductModel"
        )

        assert (
            reconcile_result.update[0].expected.function_name
            == reconcile_result.update[0].existing.function_name
            == "create_product_model"
        )

    def test_from_parameter_fixture(self, workspace_context: WorkspaceContext) -> None:
        project_context = get_project_context(workspace_context, "parameter")
        expected_result = collect_model_helper_inventory(
            project_context, workspace_context
        )

        assert isinstance(expected_result, Success)
        expected = expected_result.unwrap()

        existing_result = collect_existing_helper_inventory(
            workspace_context=workspace_context,
            target_project=project_context,
        )
        assert isinstance(existing_result, Success)
        existing = existing_result.unwrap()

        reconcile_result = reconcile(existing=existing, expected=expected)

        print(format_object(reconcile_result, depth=4))
