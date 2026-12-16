from gyomu_ai.execution._internal import probe as probe_module


def test_get_value() -> None:
    assert probe_module.get_value() == "probe"
