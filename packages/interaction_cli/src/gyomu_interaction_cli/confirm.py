import subprocess

from questionary import confirm


def confirm_or_cancel() -> bool:
    """Ask the user to confirm or cancel an interaction.

    Returns:
        bool: True if the user confirms, otherwise False.
    """
    try:
        result = confirm("Confirm?").ask()
        print(subprocess.run(["stty", "-a"], capture_output=True, text=True).stdout)
    except (EOFError, KeyboardInterrupt):
        return False

    return result is True
