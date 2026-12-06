from gyomu_config.cache.file import FileState


def create_file_state(
    mtime_ns: int = 1,
    size: int = 1,
) -> FileState:
    return FileState(
        mtime_ns=mtime_ns,
        size=size,
    )
