import pytest

from incident_structurer.prompt import SYSTEM_PROMPT, build_messages


def test_prompt_preserves_non_inference_rules() -> None:
    messages = build_messages("Usuários relatam erro 502 no portal.")

    assert messages[0]["content"] == SYSTEM_PROMPT
    assert "Não invente datas" in messages[0]["content"]
    assert "Usuários relatam erro 502 no portal." in messages[1]["content"]


def test_empty_report_is_rejected_before_model_call() -> None:
    with pytest.raises(ValueError, match="não pode ser vazio"):
        build_messages("  ")
