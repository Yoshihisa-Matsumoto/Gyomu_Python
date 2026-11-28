from gyomu_interaction_cli.editor.protocol import TextEditorConfig


def create_text_editor_config(
    name: str = "test",
    command: str = "test",
) -> TextEditorConfig:
    return TextEditorConfig(
        name=name,
        command=command,
    )
