import pytest
from gyomu_schema.error.base import BaseError
from gyomu_schema.error.database import DatabaseError
from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.validation import ValidationError


def test_error_can_preserve_cause() -> None:
    cause = ValueError("invalid configuration")

    with pytest.raises(GyomuIoError) as exc_info:
        try:
            raise cause
        except ValueError as error:
            raise GyomuIoError(
                message="Invalid configuration",
                layer=IOLayer.FILESYSTEM,
                operation=IOOperation.READ,
                context="test",
            ).chain(error) from error

    assert exc_info.value.__cause__ is cause


def test_config_error_is_base_error() -> None:
    error = GyomuIoError(
        message="Invalid configuration",
        layer=IOLayer.FILESYSTEM,
        operation=IOOperation.READ,
    )

    assert isinstance(error, BaseError)
    assert isinstance(error, Exception)


def test_database_error_is_base_error() -> None:
    error = DatabaseError("database error")

    assert isinstance(error, BaseError)
    assert isinstance(error, Exception)


def test_validation_error_is_base_error() -> None:
    error = ValidationError("invalid value")

    assert isinstance(error, BaseError)


def test_gyomu_io_error_is_base_error() -> None:
    error = GyomuIoError(
        "I/O error",
        layer=IOLayer.FILESYSTEM,
        operation=IOOperation.READ,
    )

    assert isinstance(error, BaseError)
