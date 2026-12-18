from uuid import UUID

from gyomu_infra.db.mapper.parameter_master import (
    to_model_for_insert,
    to_model_for_select,
    to_model_for_update,
    to_schema,
)
from gyomu_infra.db.model.generated.models import GyomuParamMaster
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.parameter.parameter_master import (
    ParameterMaster,
    ParameterMasterCreate,
    ParameterMasterUpdate,
)
from pytest_mock import MockerFixture
from returns.result import Failure, Success
from uuid6 import uuid7

id = UUID("019dbc9c-221b-7aa9-b2b7-3cacf8bcb8d6")


class TestToSchema:
    def test_success(self) -> None:
        model = GyomuParamMaster(
            id=uuid7(),
            item_key="test_key",
            item_value="test_value",
            item_fromdate="20206/04/01",
        )

        result = to_schema(model)

        assert result == ParameterMaster(
            id=model.id,
            item_key=model.item_key,
            item_value=model.item_value,
            item_fromdate=model.item_fromdate,
        )


class TestToModelForSelect:
    def test_success(self) -> None:
        schema = ParameterMaster(
            id=uuid7(),
            item_key="test_key",
            item_value="test_value",
            item_fromdate="2026/01/01",
        )

        result = to_model_for_select(schema)

        assert isinstance(result, GyomuParamMaster)
        assert result.id == schema.id
        assert result.item_key == schema.item_key
        assert result.item_value == schema.item_value
        assert result.item_fromdate == schema.item_fromdate


class TestToModelForInsert:
    def test_success(self, mocker: MockerFixture) -> None:
        generated_id = uuid7()
        mocker.patch(
            "gyomu_infra.db.mapper.parameter_master.uuid7",
            return_value=generated_id,
        )
        schema = ParameterMasterCreate(
            item_key="test_key",
            item_value="test_value",
            item_fromdate="2026/01/01",
        )

        result = to_model_for_insert(schema)

        assert result == {
            "id": generated_id,
            "item_key": schema.item_key,
            "item_value": schema.item_value,
            "item_fromdate": schema.item_fromdate,
        }


class TestToModelForUpdate:
    def test_excludes_unset_fields(self) -> None:
        schema = ParameterMasterUpdate(
            id=id,
            item_value="new-value",
        )

        result = to_model_for_update(schema)

        assert isinstance(result, Success)
        assert result.unwrap() == {
            "item_value": "new-value",
        }

    def test_allows_explicit_none_for_nullable_field(self) -> None:
        schema = ParameterMasterUpdate(
            id=id,
            item_fromdate=None,
        )

        result = to_model_for_update(schema)

        assert isinstance(result, Success)
        assert result.unwrap() == {
            "item_fromdate": None,
        }

    def test_rejects_none_for_non_nullable_field(self) -> None:
        schema = ParameterMasterUpdate(
            id=id,
            item_value=None,
        )

        result = to_model_for_update(schema)

        assert isinstance(result, Failure)

        error = result.failure()

        assert isinstance(error, ValidationError)

    def test_returns_empty_dict_for_empty_update(self) -> None:
        schema = ParameterMasterUpdate(id=id)

        result = to_model_for_update(schema)

        assert isinstance(result, Success)
        assert result.unwrap() == {}
