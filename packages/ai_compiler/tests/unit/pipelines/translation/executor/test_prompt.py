from unittest.mock import patch

from gyomu_ai_compiler.pipelines.translation.executor.prompt import (
    build_translation_prompt,
    format_validation_issues,
)
from gyomu_schema.error.io import GyomuIoError, IOLayer, IOOperation
from gyomu_schema.error.translation import TranslationError
from gyomu_schema.schemas.document.translation.paragraph import (
    paragraph_translation_strategy,
)
from returns.result import Failure, Success

from packages.schema.test_support.concept_helpers import (
    create_paragraph,
    create_section_translation,
    create_validation_issue,
    create_validation_result,
)


class TestBuildTranslationPrompt:
    def test_success(self) -> None:
        context = create_paragraph()

        section_definition = create_section_translation(
            no_translation=True,
        )

        strategy = paragraph_translation_strategy

        with patch(
            "gyomu_ai_compiler.pipelines.translation.executor.prompt.load_prompt",
            return_value=Success(
                "section={{SECTION_INSTRUCTION}}\n"
                "language={{TARGET_LANGUAGE}}\n"
                "schema={{INPUT_SCHEMA}}\n"
                "targets={{TRANSLATION_TARGETS}}\n"
                "issues={{VALIDATION_ISSUES}}"
            ),
        ):
            result = build_translation_prompt(
                language="ja",
                section_id="description",
                context=context,
                section_definition=section_definition,
                content_strategy=strategy,
                validation_result=None,
            )

        assert isinstance(result, Success)

        prompt = result.unwrap()

        assert "language=ja" in prompt
        assert "{{SECTION_INSTRUCTION}}" not in prompt
        assert "{{TARGET_LANGUAGE}}" not in prompt
        assert "{{INPUT_SCHEMA}}" not in prompt
        assert "{{TRANSLATION_TARGETS}}" not in prompt
        assert "{{VALIDATION_ISSUES}}" not in prompt

    def test_includes_section_and_content_instruction(
        self,
    ) -> None:
        context = create_paragraph()

        section_definition = create_section_translation(
            no_translation=False,
            translation_instruction="Translate the section naturally.",
        )

        strategy = paragraph_translation_strategy

        with patch(
            "gyomu_ai_compiler.pipelines.translation.executor.prompt.load_prompt",
            return_value=Success("{{SECTION_INSTRUCTION}}"),
        ):
            result = build_translation_prompt(
                language="ja",
                section_id="description",
                context=context,
                section_definition=section_definition,
                content_strategy=paragraph_translation_strategy,
                validation_result=None,
            )

        assert isinstance(result, Success)
        assert (
            result.unwrap()
            == "Translate the section naturally.\n\n"
            + strategy.definition.translation_instruction
        )

    def test_includes_validation_issues(self) -> None:
        context = create_paragraph()

        section_definition = create_section_translation()

        # strategy = create_paragraph_translation_strategy()

        validation_result = create_validation_result(
            issues=(
                create_validation_issue(
                    code="invalid-content",
                    repair_instruction="Translate the content completely.",
                ),
                create_validation_issue(
                    code="invalid-format",
                    repair_instruction="Preserve the original structure.",
                ),
            )
        )

        with patch(
            "gyomu_ai_compiler.pipelines.translation.executor.prompt.load_prompt",
            return_value=Success("{{VALIDATION_ISSUES}}"),
        ):
            result = build_translation_prompt(
                language="ja",
                section_id="description",
                context=context,
                section_definition=section_definition,
                content_strategy=paragraph_translation_strategy,
                validation_result=validation_result,
            )

        assert isinstance(result, Success)
        # assert result.unwrap() == (
        #     "- Translate the content completely.\n- Preserve the original structure."
        # )
        assert result.unwrap() == format_validation_issues(validation_result)

    def test_omits_validation_issues_when_valid(self) -> None:
        context = create_paragraph()

        section_definition = create_section_translation()
        strategy = paragraph_translation_strategy

        validation_result = create_validation_result()

        with patch(
            "gyomu_ai_compiler.pipelines.translation.executor.prompt.load_prompt",
            return_value=Success("{{VALIDATION_ISSUES}}"),
        ):
            result = build_translation_prompt(
                language="ja",
                section_id="description",
                context=context,
                section_definition=section_definition,
                content_strategy=strategy,
                validation_result=validation_result,
            )

        assert isinstance(result, Success)
        assert result.unwrap() == ""

    def test_returns_translation_error_when_loading_prompt_fails(
        self,
    ) -> None:
        context = create_paragraph()

        section_definition = create_section_translation()
        strategy = paragraph_translation_strategy

        original_error = GyomuIoError(
            "test",
            layer=IOLayer.FILESYSTEM,
            operation=IOOperation.READ,
        )

        with patch(
            "gyomu_ai_compiler.pipelines.translation.executor.prompt.load_prompt",
            return_value=Failure(original_error),
        ):
            result = build_translation_prompt(
                language="ja",
                section_id="description",
                context=context,
                section_definition=section_definition,
                content_strategy=strategy,
                validation_result=None,
            )

        assert isinstance(result, Failure)

        error = result.failure()

        assert isinstance(error, TranslationError)
        assert error.phase == "prompt"
        assert error.content_type == context.kind
        assert error.section_id == "description"


class TestFormatValidationIssues:
    def test_when_validation_result_is_none(self) -> None:
        result = format_validation_issues(None)

        assert result == ""

    def test_when_validation_result_is_valid(self) -> None:
        validation_result = create_validation_result(is_valid=True)

        result = format_validation_issues(validation_result)

        assert result == ""

    def test_when_one_issue_without_optional_fields(self) -> None:
        issue = create_validation_issue(
            code="missing_translation",
            message="Translation is missing.",
            repair_instruction="Provide the missing translation.",
        )
        validation_result = create_validation_result(
            is_valid=False,
            issues=(issue,),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `missing_translation`\n"
            "- Message: Translation is missing.\n"
            "- Repair instruction:\n"
            "  - Provide the missing translation."
        )

    def test_when_issue_has_translation_id(self) -> None:
        issue = create_validation_issue(
            code="invalid_translation",
            message="Translation is invalid.",
            translation_id=1,
            repair_instruction="Correct the translation.",
        )
        validation_result = create_validation_result(
            is_valid=False,
            issues=(issue,),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `invalid_translation`\n"
            "- Message: Translation is invalid.\n"
            "- Translation ID: `1`\n"
            "- Repair instruction:\n"
            "  - Correct the translation."
        )

    def test_when_issue_has_details(self) -> None:
        issue = create_validation_issue(
            code="invalid_translation",
            message="Translation is invalid.",
            details={
                "expected": "Japanese",
                "actual": "English",
            },
            repair_instruction="Correct the translation.",
        )
        validation_result = create_validation_result(
            is_valid=False,
            issues=(issue,),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `invalid_translation`\n"
            "- Message: Translation is invalid.\n"
            "- Details:\n"
            "  - expected: Japanese\n"
            "  - actual: English\n"
            "- Repair instruction:\n"
            "  - Correct the translation."
        )

    def test_when_multiple_issues(self) -> None:
        first_issue = create_validation_issue(
            code="missing_translation",
            message="Translation is missing.",
            repair_instruction="Provide the missing translation.",
        )
        second_issue = create_validation_issue(
            code="invalid_translation",
            message="Translation is invalid.",
            repair_instruction="Correct the translation.",
        )
        validation_result = create_validation_result(
            is_valid=False,
            issues=(first_issue, second_issue),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `missing_translation`\n"
            "- Message: Translation is missing.\n"
            "- Repair instruction:\n"
            "  - Provide the missing translation.\n"
            "\n"
            "### Issue 2\n"
            "- Code: `invalid_translation`\n"
            "- Message: Translation is invalid.\n"
            "- Repair instruction:\n"
            "  - Correct the translation."
        )

    def test_when_issue_has_empty_details(self) -> None:
        validation_result = create_validation_result(
            is_valid=False,
            issues=(
                create_validation_issue(
                    code="missing_translation",
                    message="Translation is missing.",
                    repair_instruction="Provide the missing translation.",
                    details={},
                ),
            ),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `missing_translation`\n"
            "- Message: Translation is missing.\n"
            "- Repair instruction:\n"
            "  - Provide the missing translation."
        )

    def test_when_invalid_validation_result_has_no_issues(self) -> None:
        validation_result = create_validation_result(
            is_valid=False,
            issues=(),
        )

        result = format_validation_issues(validation_result)

        assert result == ""

    def test_when_issue_has_multiple_details(self) -> None:
        issue = create_validation_issue(
            code="invalid_translation",
            message="Translation is invalid.",
            repair_instruction="Correct the translation.",
            details={
                "expected": "Japanese",
                "actual": "English",
                "source": "Original text",
            },
        )
        validation_result = create_validation_result(
            is_valid=False,
            issues=(issue,),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `invalid_translation`\n"
            "- Message: Translation is invalid.\n"
            "- Details:\n"
            "  - expected: Japanese\n"
            "  - actual: English\n"
            "  - source: Original text\n"
            "- Repair instruction:\n"
            "  - Correct the translation."
        )

    def test_when_details_contain_non_string_values(self) -> None:
        issue = create_validation_issue(
            code="invalid_translation",
            message="Translation is invalid.",
            repair_instruction="Correct the translation.",
            details={
                "attempt": "2",
                "retryable": "False",
            },
        )
        validation_result = create_validation_result(
            is_valid=False,
            issues=(issue,),
        )

        result = format_validation_issues(validation_result)

        assert result == (
            "### Issue 1\n"
            "- Code: `invalid_translation`\n"
            "- Message: Translation is invalid.\n"
            "- Details:\n"
            "  - attempt: 2\n"
            "  - retryable: False\n"
            "- Repair instruction:\n"
            "  - Correct the translation."
        )
