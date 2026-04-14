import pytest
from unittest.mock import patch, MagicMock
from llm_wrapper import send_prompt


def test_send_prompt_raises_for_groq():
    with pytest.raises(NotImplementedError):
        send_prompt("sys", "user", provider="groq")


def test_send_prompt_raises_for_unknown_provider():
    with pytest.raises(ValueError, match="Unknown provider"):
        send_prompt("sys", "user", provider="badprovider")


def test_send_prompt_raises_when_api_key_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        send_prompt("sys", "user", provider="openai")


def test_send_prompt_openai_success(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    mock_resp = MagicMock()
    mock_resp.choices[0].message.content = "refactored code"
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_resp

    with patch("llm_wrapper.openai") as mock_openai:
        mock_openai.OpenAI.return_value = mock_client
        result = send_prompt("system text", "user text", provider="openai")

    assert result == "refactored code"
    mock_client.chat.completions.create.assert_called_once()
    call_kwargs = mock_client.chat.completions.create.call_args[1]
    messages = call_kwargs["messages"]
    assert messages[0] == {"role": "system", "content": "system text"}
    assert messages[1] == {"role": "user", "content": "user text"}
