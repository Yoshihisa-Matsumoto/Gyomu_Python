import gyomu_ai.execution._internal.observer as observer_module
import pytest
from gyomu_schema.option.retry import RetryObserver


class TestGetRetryObserver:
    def test_returns_none_when_observer_is_not_registered(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(observer_module, "__OBSERVER", None)

        result = observer_module.get_retry_observer()

        assert result is None

    def test_returns_registered_observer(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(observer_module, "__OBSERVER", None)
        observer = RetryObserver()

        observer_module.register_retry_observer(observer)

        result = observer_module.get_retry_observer()

        assert result is observer

    def test_raises_value_error_when_observer_is_already_registered(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(observer_module, "__OBSERVER", None)
        observer = RetryObserver()
        another_observer = RetryObserver()

        observer_module.register_retry_observer(observer)

        with pytest.raises(
            ValueError,
            match="RetryObserver is already registered",
        ):
            observer_module.register_retry_observer(another_observer)

    def test_preserves_first_observer_when_second_registration_fails(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(observer_module, "__OBSERVER", None)
        observer = RetryObserver()
        another_observer = RetryObserver()

        observer_module.register_retry_observer(observer)

        with pytest.raises(ValueError):
            observer_module.register_retry_observer(another_observer)

        result = observer_module.get_retry_observer()

        assert result is observer


class TestRegisterRetryObserver:
    def test_registers_observer_and_returns_none(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(observer_module, "__OBSERVER", None)
        observer = RetryObserver()

        result = observer_module.register_retry_observer(observer)

        assert result is None
        assert observer_module.get_retry_observer() is observer
