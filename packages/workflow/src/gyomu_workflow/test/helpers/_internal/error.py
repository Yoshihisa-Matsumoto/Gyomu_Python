from gyomu_schema.error.gyomu import GyomuError, GyomuErrorReason


def wrap_gyomu_error(
    error: BaseException, message: str, reason: GyomuErrorReason = "external_failure"
) -> GyomuError:
    """Wrap a base exception into a GyomuError.

    Args:
        error (BaseException): The base exception to chain.
        message (str): The error message.
        reason (GyomuErrorReason): The reason for the Gyomu error.

    Returns:
        GyomuError: The wrapped Gyomu error.
    """
    return GyomuError(
        message=message,
        domain="Test Workflow",
        operation="Helper Inventories",
        reason=reason,
    ).chain(error)
