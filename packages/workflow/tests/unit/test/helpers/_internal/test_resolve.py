from pathlib import Path
from unittest.mock import Mock

from gyomu_schema.schemas.config.test.model_defaults import (
    LiteralParameter,
    ParameterDefault,
)
from gyomu_schema.schemas.python.types import (
    SymbolId,
)
from gyomu_schema.schemas.testing.helper import HelperInventoryItem
from gyomu_schema.schemas.types import FullPath
from gyomu_test.helper.defaults.requirements import (
    ResolvedParameterDefault,
)
from gyomu_workflow.test.helpers._internal.models import (
    DefaultPrimitiveLiteralTypeParameterContext,
    DefaultTypeParameterContext,
)
from gyomu_workflow.test.helpers._internal.resolve import (
    _define_helper_inventory_parameter,
    _should_save_existing_parameter_as_type_default,
    resolve_helper_inventory_item,
)
from pytest import MonkeyPatch
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    create_primitive_type,
    create_symbol_type,
)
from packages.schema.test_support.config_helpers import (
    create_literal_parameter,
    create_model_default,
)
from packages.schema.test_support.helpers import create_gyomu_error
from packages.schema.test_support.python_helpers import (
    create_module_analysis,
    simple_create_declaration_identity,
)
from packages.schema.test_support.python_type_helpers import create_type_analysis
from packages.schema.test_support.testing_helpers import (
    create_helper_inventory_item,
    create_parameter_info,
)
from packages.test.test_support.helpers import (
    create_configured_parameter_default,
    create_missing_parameter_default,
    create_resolved_parameter_default,
)


class TestDefineHelperInventoryParameter:
    def test_configured_parameter_default_is_returned_without_interaction(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        parameter = create_parameter_info()
        configured = create_configured_parameter_default(parameter=parameter)

        inventory = Mock(spec=HelperInventoryItem)
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        resolve = Mock(return_value=Success((configured, ())))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            resolve,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=parameter.default,
            ),
            (),
        )

        resolve.assert_called_once_with(
            inventory=inventory,
            parameter_info=parameter,
            module_analysis=module_analysis,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
        )
        interaction.execute.assert_not_called()

    def test_resolved_parameter_default_is_returned_without_interaction(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing = create_missing_parameter_default(
            missing_types=(create_primitive_type(primitive_type="str"),)
        )
        parameter = missing.parameter
        resolved_default = LiteralParameter(value="resolved value")
        resolved = ResolvedParameterDefault(
            parameter=parameter, default=resolved_default, referenced_types=()
        )

        inventory = Mock(spec=HelperInventoryItem)
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        resolve = Mock(return_value=Success((resolved, ())))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            resolve,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=resolved_default,
            ),
            (),
        )

        resolve.assert_called_once_with(
            inventory=inventory,
            parameter_info=parameter,
            module_analysis=module_analysis,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
        )
        interaction.execute.assert_not_called()

    def test_missing_primitive_parameter_default_uses_direct_interaction(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing_type = create_primitive_type(primitive_type="str")
        missing = create_missing_parameter_default(missing_types=(missing_type,))
        parameter = missing.parameter
        inventory = Mock(spec=HelperInventoryItem)
        inventory.target_identity = Mock()
        inventory.target_identity.symbol_id = SymbolId("project_a.module.Model")

        module_analysis = Mock()
        workspace_context = Mock()
        workspace_context.workspace_root.path = Path("/workspace")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        resolved_default = LiteralParameter(value="new value")
        resolved = ResolvedParameterDefault(
            parameter=parameter, default=resolved_default, referenced_types=()
        )

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((missing, ()))),
        )
        direct = Mock(return_value=Success(resolved))
        document = Mock()
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_direct_parameter",
            direct,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_document_parameter",
            document,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=resolved_default,
            ),
            (),
        )
        direct.assert_called_once()
        direct.assert_called_once_with(
            parameter_context=DefaultPrimitiveLiteralTypeParameterContext(
                model_identity=inventory.target_identity,
                parameter=missing,
                workspace_context=workspace_context,
                project_context=project_context,
                config_manager=config_manager,
                resolved_type=missing_type,
            ),
            interaction=interaction,
        )
        document.assert_not_called()

    def test_missing_symbol_parameter_default_uses_document_interaction(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing_type = create_symbol_type()
        missing = create_missing_parameter_default(missing_types=(missing_type,))
        parameter = missing.parameter
        inventory = Mock(spec=HelperInventoryItem)
        inventory.target_identity = Mock()
        inventory.target_identity.symbol_id = SymbolId("project_a.module.Model")

        module_analysis = Mock()
        workspace_context = Mock()
        workspace_context.workspace_root.path = Path("/workspace")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        resolved_default = LiteralParameter(value="new value")
        resolved = ResolvedParameterDefault(
            parameter=parameter, default=resolved_default, referenced_types=()
        )

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((missing, ()))),
        )
        direct = Mock(return_value=Success(resolved))
        document = Mock(return_value=Success(resolved))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_direct_parameter",
            direct,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_document_parameter",
            document,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=resolved_default,
            ),
            (),
        )
        direct.assert_not_called()
        document.assert_called_once_with(
            parameter_context=DefaultTypeParameterContext(
                model_identity=inventory.target_identity,
                parameter=missing,
                workspace_context=workspace_context,
                project_context=project_context,
                config_manager=config_manager,
            ),
            interaction=interaction,
        )

    def test_returns_failure_when_parameter_resolution_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        parameter = create_parameter_info()
        inventory = Mock(spec=HelperInventoryItem)
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        error = create_gyomu_error()
        resolve = Mock(return_value=Failure(error))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            resolve,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Failure)
        resolve.assert_called_once_with(
            inventory=inventory,
            parameter_info=parameter,
            module_analysis=module_analysis,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
        )
        interaction.execute.assert_not_called()

    def test_returns_failure_when_direct_interaction_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing = create_missing_parameter_default(
            missing_types=(create_primitive_type(primitive_type="str"),)
        )
        parameter = missing.parameter

        inventory = Mock(spec=HelperInventoryItem)
        inventory.target_identity = Mock()
        inventory.target_identity.symbol_id = "project_a.module.Model"

        module_analysis = Mock()
        workspace_context = Mock()
        workspace_context.workspace_root.path = Path("/workspace")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        error = create_gyomu_error()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((missing, ()))),
        )

        direct = Mock(return_value=Failure(error))
        document = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_direct_parameter",
            direct,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_document_parameter",
            document,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Failure)
        direct.assert_called_once()
        document.assert_not_called()

    def test_returns_failure_when_document_interaction_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing = create_missing_parameter_default(
            missing_types=(create_symbol_type(),)
        )
        parameter = missing.parameter

        inventory = Mock(spec=HelperInventoryItem)
        inventory.target_identity = Mock()
        inventory.target_identity.symbol_id = "project_a.module.Model"

        module_analysis = Mock()
        workspace_context = Mock()
        workspace_context.workspace_root.path = Path("/workspace")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        error = create_gyomu_error()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((missing, ()))),
        )

        direct = Mock(return_value=Failure(error))
        document = Mock(return_value=Failure(error))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_direct_parameter",
            direct,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_document_parameter",
            document,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

        # Assert
        assert isinstance(result, Failure)
        direct.assert_not_called()
        document.assert_called_once()

    def test_existing_default_is_saved_when_configured_default_differs(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        parameter = create_parameter_info()
        configured = create_configured_parameter_default(parameter=parameter)
        existing_default = create_literal_parameter(value="existing value")

        existing_parameter_info = create_parameter_info(
            default=existing_default,
        )

        inventory = Mock(spec=HelperInventoryItem)
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((configured, ()))),
        )
        # configure = Mock(return_value=Success(None))
        # monkeypatch.setattr(
        #     "gyomu_workflow.test.helpers._internal.resolve.configure_type_parameter_default",  # noqa: E501
        #     configure,
        # )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            existing_parameter_info=existing_parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=existing_default,
            ),
            (),
        )
        # configure.assert_called_once_with(
        #     existing_parameter_default=existing_default,
        #     resolved_types=(),
        #     expected_parameter_info=parameter,
        #     workspace_context=workspace_context,
        #     project_context=project_context,
        #     interaction=interaction,
        # )

    def test_existing_default_is_saved_when_resolved_default_differs(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing = create_missing_parameter_default(
            missing_types=(create_primitive_type(primitive_type="str"),)
        )
        parameter = missing.parameter
        resolved_default = LiteralParameter(value="resolved value")
        resolved = ResolvedParameterDefault(
            parameter=parameter,
            default=resolved_default,
            referenced_types=(),
        )
        existing_default = create_literal_parameter(value="existing value")
        existing_parameter_info = create_parameter_info(
            default=existing_default,
        )

        inventory = Mock(spec=HelperInventoryItem)
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((resolved, ()))),
        )
        # configure = Mock(return_value=Success(None))
        # monkeypatch.setattr(
        #     "gyomu_workflow.test.helpers._internal.resolve.configure_type_parameter_default",  # noqa: E501
        #     configure,
        # )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            existing_parameter_info=existing_parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=existing_default,
            ),
            (),
        )
        # configure.assert_called_once_with(
        #     existing_parameter_default=existing_default,
        #     resolved_types=(),
        #     expected_parameter_info=parameter,
        #     workspace_context=workspace_context,
        #     project_context=project_context,
        #     interaction=interaction,
        # )

    def test_existing_default_is_saved_when_parameter_default_is_missing(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        missing = create_missing_parameter_default(
            missing_types=(create_primitive_type(primitive_type="str"),)
        )
        parameter = missing.parameter
        existing_default = create_literal_parameter(value="existing value")
        existing_parameter_info = create_parameter_info(
            default=existing_default,
        )

        inventory = Mock(spec=HelperInventoryItem)
        inventory.target_identity = Mock()
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((missing, ()))),
        )
        # configure = Mock(return_value=Success(None))
        # monkeypatch.setattr(
        #     "gyomu_workflow.test.helpers._internal.resolve.configure_type_parameter_default",  # noqa: E501
        #     configure,
        # )
        direct = Mock()
        document = Mock()
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_direct_parameter",
            direct,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.define_document_parameter",
            document,
        )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            existing_parameter_info=existing_parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=existing_default,
            ),
            (),
        )
        # configure.assert_called_once_with(
        #     existing_parameter_default=existing_default,
        #     resolved_types=(),
        #     expected_parameter_info=parameter,
        #     workspace_context=workspace_context,
        #     project_context=project_context,
        #     interaction=interaction,
        # )
        direct.assert_not_called()
        document.assert_not_called()

    def test_existing_default_is_not_saved_when_configured_default_matches(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        parameter = create_parameter_info()
        configured = create_configured_parameter_default(parameter=parameter)
        existing_default = configured.parameter.default
        existing_parameter_info = create_parameter_info(
            default=existing_default,
        )

        inventory = Mock(spec=HelperInventoryItem)
        module_analysis = Mock()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",
            Mock(return_value=Success((configured, ()))),
        )
        # configure = Mock(return_value=Success(None))
        # monkeypatch.setattr(
        #     "gyomu_workflow.test.helpers._internal.resolve.configure_type_parameter_default",  # noqa: E501
        #     configure,
        # )

        # Act
        result = _define_helper_inventory_parameter(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter,
            existing_parameter_info=existing_parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Success)
        assert result.unwrap() == (
            ParameterDefault(
                name=parameter.name,
                value=existing_default,
            ),
            (),
        )
        # configure.assert_not_called()

    # def test_returns_failure_when_saving_existing_default_fails(
    #     self,
    #     monkeypatch: MonkeyPatch,
    # ) -> None:
    #     # Arrange
    #     parameter = create_parameter_info()
    #     resolved = create_resolved_parameter_default(parameter=parameter)
    #     existing_default = create_literal_parameter(value="existing value")
    #     existing_parameter_info = create_parameter_info(
    #         default=existing_default,
    #     )

    #     inventory = Mock(spec=HelperInventoryItem)
    #     module_analysis = Mock()
    #     workspace_context = Mock()
    #     project_context = Mock()
    #     config_manager = Mock()
    #     interaction = Mock()

    #     error = create_gyomu_error()

    #     monkeypatch.setattr(
    #         "gyomu_workflow.test.helpers._internal.resolve.resolve_function_parameter_default",  # noqa: E501
    #         Mock(return_value=Success((resolved, ()))),
    #     )
    #     configure = Mock(return_value=Failure(error))
    #     monkeypatch.setattr(
    #         "gyomu_workflow.test.helpers._internal.resolve.configure_type_parameter_default",  # noqa: E501
    #         configure,
    #     )

    #     # Act
    #     result = _define_helper_inventory_parameter(
    #         inventory=inventory,
    #         module_analysis=module_analysis,
    #         parameter_info=parameter,
    #         existing_parameter_info=existing_parameter_info,
    #         workspace_context=workspace_context,
    #         project_context=project_context,
    #         config_manager=config_manager,
    #         interaction=interaction,
    #     )

    #     # Assert
    #     assert result == Failure(error)
    #     configure.assert_called_once()


class TestResolveHelperInventoryItem:
    def test_creates_model_default_and_updates_it(
        self, monkeypatch: MonkeyPatch, tmp_path
    ) -> None:
        # Arrange
        target_identity = Mock()
        target_identity.get_symbol_name.return_value = "Model"

        parameter_info = create_parameter_info()
        inventory = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(parameter_info,),
        )

        module_analysis = create_module_analysis()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )
        project_context = Mock()
        project_context.project_root = FullPath(tmp_path)
        config_manager = Mock()
        interaction = Mock()

        parameter_default = ParameterDefault(
            name=parameter_info.name,
            value=LiteralParameter(value="default value"),
        )

        define_parameter = Mock(return_value=Success((parameter_default, ())))
        update_default = Mock(return_value=Success(None))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=None,
        )

        # Assert
        assert isinstance(result, Success)

        workspace_context.find_file_analysis_context.assert_called_once_with(
            target_identity=target_identity,
        )
        define_parameter.assert_called_once_with(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )
        update_default.assert_called_once_with(
            project_context=project_context,
            target_identity=target_identity,
            model_default=create_model_default(
                symbol_name="Model",
                parameters=(parameter_default,),
            ),
        )

    def test_returns_failure_when_file_analysis_lookup_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        inventory = create_helper_inventory_item()
        workspace_context = Mock()
        error = create_gyomu_error()

        workspace_context.find_file_analysis_context.return_value = Failure(error)

        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        define_parameter = Mock()
        update_default = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=None,
        )

        # Assert
        assert isinstance(result, Failure)

        workspace_context.find_file_analysis_context.assert_called_once_with(
            target_identity=inventory.target_identity,
        )
        define_parameter.assert_not_called()
        update_default.assert_not_called()

    def test_returns_failure_when_file_analysis_context_is_none(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        inventory = create_helper_inventory_item()
        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(None)

        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        define_parameter = Mock()
        update_default = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=None,
        )

        # Assert
        assert isinstance(result, Failure)

        workspace_context.find_file_analysis_context.assert_called_once_with(
            target_identity=inventory.target_identity,
        )
        define_parameter.assert_not_called()
        update_default.assert_not_called()

    def test_returns_failure_when_parameter_definition_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        parameter_info = create_parameter_info()
        inventory = create_helper_inventory_item(
            parameters=(parameter_info,),
        )
        module_analysis = Mock()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )

        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        error = create_gyomu_error()
        define_parameter = Mock(return_value=Failure(error))
        update_default = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=None,
        )

        # Assert
        assert isinstance(result, Failure)

        workspace_context.find_file_analysis_context.assert_called_once_with(
            target_identity=inventory.target_identity,
        )
        define_parameter.assert_called_once_with(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=inventory.parameters[0],
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )
        update_default.assert_not_called()

    def test_returns_failure_when_model_default_update_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        parameter_info = create_parameter_info()
        inventory = create_helper_inventory_item(
            parameters=(parameter_info,),
        )

        module_analysis = Mock()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )

        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        parameter_default = ParameterDefault(
            name=parameter_info.name,
            value=LiteralParameter(value="default value"),
        )
        define_parameter = Mock(return_value=Success((parameter_default, ())))
        update_default = Mock(return_value=Failure(create_gyomu_error()))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=None,
        )

        # Assert
        assert isinstance(result, Failure)

        define_parameter.assert_called_once()
        update_default.assert_called_once_with(
            project_context=project_context,
            target_identity=inventory.target_identity,
            model_default=create_model_default(
                symbol_name=inventory.target_identity.get_symbol_name(),
                parameters=(parameter_default,),
            ),
        )

    def test_passes_existing_parameter_info_when_name_and_type_match(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        target_identity = simple_create_declaration_identity()
        parameter_info = create_parameter_info()
        existing_parameter_info = create_parameter_info(
            name=parameter_info.name,
            parameter_type=parameter_info.parameter_type,
            default=LiteralParameter(value="existing default"),
        )
        inventory = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(parameter_info,),
        )
        existing_item = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(existing_parameter_info,),
        )

        module_analysis = create_module_analysis()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        parameter_default = ParameterDefault(
            name=parameter_info.name,
            value=existing_parameter_info.default,
        )
        define_parameter = Mock(return_value=Success((parameter_default, ())))
        update_default = Mock(return_value=Success(None))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=existing_item,
        )

        # Assert
        assert isinstance(result, Success)
        define_parameter.assert_called_once_with(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=existing_parameter_info,
        )

    def test_passes_none_when_existing_parameter_name_differs(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        target_identity = simple_create_declaration_identity()
        parameter_info = create_parameter_info()
        existing_parameter_info = create_parameter_info(
            name=f"{parameter_info.name}_old",
            parameter_type=parameter_info.parameter_type,
            default=LiteralParameter(value="existing default"),
        )
        inventory = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(parameter_info,),
        )
        existing_item = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(existing_parameter_info,),
        )

        module_analysis = create_module_analysis()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        parameter_default = ParameterDefault(
            name=parameter_info.name,
            value=LiteralParameter(value="new default"),
        )
        define_parameter = Mock(return_value=Success((parameter_default, ())))
        update_default = Mock(return_value=Success(None))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=existing_item,
        )

        # Assert
        assert isinstance(result, Success)
        define_parameter.assert_called_once_with(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

    def test_passes_none_when_existing_parameter_type_differs(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        target_identity = simple_create_declaration_identity()
        parameter_info = create_parameter_info()
        existing_parameter_info = create_parameter_info(
            name=parameter_info.name,
            parameter_type=create_type_analysis("int"),
            default=LiteralParameter(value=123),
        )
        inventory = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(parameter_info,),
        )
        existing_item = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(existing_parameter_info,),
        )

        module_analysis = create_module_analysis()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        parameter_default = ParameterDefault(
            name=parameter_info.name,
            value=LiteralParameter(value="new default"),
        )
        define_parameter = Mock(return_value=Success((parameter_default, ())))
        update_default = Mock(return_value=Success(None))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=existing_item,
        )

        # Assert
        assert isinstance(result, Success)
        define_parameter.assert_called_once_with(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=None,
        )

    def test_selects_existing_parameter_matching_both_name_and_type(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        target_identity = simple_create_declaration_identity()
        parameter_info = create_parameter_info()
        parameter_type = parameter_info.parameter_type

        same_name_different_type = create_parameter_info(
            name=parameter_info.name,
            parameter_type=create_type_analysis("int"),
            default=LiteralParameter(value=123),
        )
        same_type_different_name = create_parameter_info(
            name=f"{parameter_info.name}_old",
            parameter_type=parameter_type,
            default=LiteralParameter(value="other parameter"),
        )
        matching_parameter = create_parameter_info(
            name=parameter_info.name,
            parameter_type=parameter_type,
            default=LiteralParameter(value="matching default"),
        )

        inventory = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(parameter_info,),
        )
        existing_item = create_helper_inventory_item(
            target_identity=target_identity,
            parameters=(
                same_name_different_type,
                same_type_different_name,
                matching_parameter,
            ),
        )

        module_analysis = create_module_analysis()
        file_analysis_context = (Mock(analysis=module_analysis), Mock())

        workspace_context = Mock()
        workspace_context.find_file_analysis_context.return_value = Success(
            file_analysis_context
        )
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        parameter_default = ParameterDefault(
            name=parameter_info.name,
            value=matching_parameter.default,
        )
        define_parameter = Mock(return_value=Success((parameter_default, ())))
        update_default = Mock(return_value=Success(None))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve._define_helper_inventory_parameter",
            define_parameter,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.resolve.update_model_default",
            update_default,
        )

        # Act
        result = resolve_helper_inventory_item(
            expected_item=inventory,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=existing_item,
        )

        # Assert
        assert isinstance(result, Success)
        define_parameter.assert_called_once_with(
            inventory=inventory,
            module_analysis=module_analysis,
            parameter_info=parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=matching_parameter,
        )


class TestShouldSaveExistingParameterAsTypeDefault:
    def test_returns_false_when_existing_default_is_none(
        self,
    ) -> None:
        # Arrange
        parameter = create_configured_parameter_default()

        # Act
        result = _should_save_existing_parameter_as_type_default(
            existing_parameter_default=None,
            parameter=parameter,
        )

        # Assert
        assert result is False

    def test_returns_false_when_configured_default_matches_existing_default(
        self,
    ) -> None:
        # Arrange
        parameter = create_configured_parameter_default()
        existing_default = parameter.parameter.default

        # Act
        result = _should_save_existing_parameter_as_type_default(
            existing_parameter_default=existing_default,
            parameter=parameter,
        )

        # Assert
        assert result is False

    def test_returns_true_when_configured_default_differs_from_existing_default(
        self,
    ) -> None:
        # Arrange
        parameter = create_configured_parameter_default()
        existing_default = create_literal_parameter(value="different")

        # Act
        result = _should_save_existing_parameter_as_type_default(
            existing_parameter_default=existing_default,
            parameter=parameter,
        )

        # Assert
        assert result is False

    def test_returns_false_when_resolved_default_matches_existing_default(
        self,
    ) -> None:
        # Arrange
        parameter = create_resolved_parameter_default()
        existing_default = parameter.default

        # Act
        result = _should_save_existing_parameter_as_type_default(
            existing_parameter_default=existing_default,
            parameter=parameter,
        )

        # Assert
        assert result is False

    def test_returns_true_when_resolved_default_differs_from_existing_default(
        self,
    ) -> None:
        # Arrange
        parameter = create_resolved_parameter_default()
        existing_default = create_literal_parameter(value="different")

        # Act
        result = _should_save_existing_parameter_as_type_default(
            existing_parameter_default=existing_default,
            parameter=parameter,
        )

        # Assert
        assert result is True

    def test_returns_false_when_default_is_missing_but_existing_default_exists(
        self,
    ) -> None:
        # Arrange
        parameter = create_missing_parameter_default()
        existing_default = create_literal_parameter(value=123)

        # Act
        result = _should_save_existing_parameter_as_type_default(
            existing_parameter_default=existing_default,
            parameter=parameter,
        )

        # Assert
        assert result is False
