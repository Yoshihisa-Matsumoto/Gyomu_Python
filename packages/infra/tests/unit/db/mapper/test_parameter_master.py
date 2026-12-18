from uuid import UUID

from gyomu_infra.db.mapper.parameter_master import to_model_for_update
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.parameter.parameter_master import ParameterMasterUpdate
from returns.result import Failure, Success

id = UUID("019dbc9c-221b-7aa9-b2b7-3cacf8bcb8d6")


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
