from pathlib import Path

from platformdirs import user_config_path


def resolve_gyomu_config_path() -> Path:
    """Resolve and return the path to the gyomu configuration file.

    Returns:
        Path: The resolved path to the gyomu configuration file.
    """
    return (
        user_config_path(
            appname="gyomu",
            appauthor=False,
            ensure_exists=False,
        )
        / "config.json"
    )
