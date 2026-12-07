"""Source-only smoke checks: no Randicor datasets, network or API keys required."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def test_source_and_build_layout():
    assert (ROOT / "src" / "app.py").is_file()
    assert (ROOT / "packaging" / "RandicorPriceExplainer.spec").is_file()
    assert (ROOT / "packaging" / "RandicorPriceExplainer.iss").is_file()
    assert (ROOT / ".env.example").is_file()
    assert (ROOT / "docs" / "DATA_SETUP.md").is_file()


def test_default_provider_is_offline(monkeypatch):
    from ai_provider import get_provider, generate_response

    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    assert get_provider() == "fake"
    assert "No external AI request" in generate_response("smoke test", provider="fake")


def test_mock_live_provider_never_contacts_network(monkeypatch):
    from ai_provider import generate_response

    client = Mock()
    client.responses.create.return_value = SimpleNamespace(
        status="completed", output_text="Mocked AI answer"
    )
    monkeypatch.setitem(
        sys.modules, "openai", SimpleNamespace(OpenAI=Mock(return_value=client))
    )
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-test-key")
    monkeypatch.setenv("OPENAI_MODEL", "synthetic-test-model")

    assert generate_response("Synthetic prompt", provider="openai") == "Mocked AI answer"
    client.responses.create.assert_called_once_with(
        model="synthetic-test-model",
        input="Synthetic prompt",
        store=False,
        max_output_tokens=12000,
    )


def test_mock_provider_errors_are_redacted(monkeypatch):
    from ai_provider import generate_response

    client = Mock()
    client.responses.create.side_effect = type(
        "AuthenticationError", (Exception,), {}
    )("SECRET_SYNTHETIC")
    monkeypatch.setitem(
        sys.modules, "openai", SimpleNamespace(OpenAI=Mock(return_value=client))
    )
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-test-key")

    with pytest.raises(RuntimeError, match="authentication") as error:
        generate_response("Synthetic prompt", provider="openai")
    assert "SECRET_SYNTHETIC" not in str(error.value)
