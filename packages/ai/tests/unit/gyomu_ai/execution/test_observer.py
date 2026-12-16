import pytest

import gyomu_ai.execution._internal.observer as observer_module


class TestGetRetryObserver:
    def test_returns_none_when_observer_is_not_registered(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(observer_module, "__OBSERVER", None)

        result = observer_module.get_retry_observer()

        assert result is None
