from pydantic import BaseModel, ConfigDict


class TextEditorConfig(BaseModel):
    """Configuration for a text editor including its name and command."""

    model_config = ConfigDict(extra="forbid")

    name: str
    """Display name of the text editor."""

    command: str
    """Command template used to launch the editor."""


VSCODE_SETTING = TextEditorConfig(
    name="VS Code", command="code --reuse-window --wait ##FILENAME##"
)
"""Predefined text editor configuration for Visual Studio Code."""
