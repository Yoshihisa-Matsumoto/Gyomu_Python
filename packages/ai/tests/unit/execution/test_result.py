from gyomu_ai.execution.result import AiAssistantTextMessage
from gyomu_schema.conversation.message import AiTextPart

from packages.schema.test_support.helpers import create_message_schema


class TestAiAssistantTextMessage_FromMessage:
    def test_creates_message_with_single_text_part(self) -> None:
        text_part = AiTextPart(text="Hello, world!")
        message = create_message_schema(parts=(text_part,))

        result = AiAssistantTextMessage.from_message(message)

        assert result.parts == (text_part,)
        assert result.text == "Hello, world!"

    def test_joins_multiple_text_parts_with_crlf(self) -> None:
        first_part = AiTextPart(text="Hello")
        second_part = AiTextPart(text="world!")
        message = create_message_schema(parts=(first_part, second_part))

        result = AiAssistantTextMessage.from_message(message)

        assert result.parts == (first_part, second_part)
        assert result.text == "Hello\r\nworld!"

    def test_creates_message_with_empty_text_when_no_parts(self) -> None:
        message = create_message_schema(parts=())

        result = AiAssistantTextMessage.from_message(message)

        assert result.parts == ()
        assert result.text == ""

    def test_preserves_empty_text_parts_when_joining(self) -> None:
        first_part = AiTextPart(text="Hello")
        empty_part = AiTextPart(text="")
        last_part = AiTextPart(text="world!")
        parts = (first_part, empty_part, last_part)
        message = create_message_schema(parts=parts)

        result = AiAssistantTextMessage.from_message(message)

        assert result.parts == parts
        assert result.text == "Hello\r\n\r\nworld!"
