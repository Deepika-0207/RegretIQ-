import json
from types import SimpleNamespace
from unittest import mock

import pytest

from backend import ai_analysis
from tests.conftest import GOOD_ANALYSIS


def fake_response(content, finish="stop"):
    choice = SimpleNamespace(message=SimpleNamespace(content=content), finish_reason=finish)
    return SimpleNamespace(choices=[choice])


def fake_client(*responses):
    client = mock.Mock()
    client.chat.completions.create.side_effect = list(responses)
    return client


def test_missing_api_key_fails_on_use_not_on_import(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(ai_analysis, "_client", None)

    with pytest.raises(ai_analysis.AnalysisError, match="GROQ_API_KEY"):
        ai_analysis._get_client()


def test_valid_response_passes():
    client = fake_client(fake_response(json.dumps(GOOD_ANALYSIS)))
    with mock.patch.object(ai_analysis, "_get_client", return_value=client):
        assert ai_analysis.analyze_decision({"decision": "x"}, [])["recommendation"] == "Proceed cautiously."

    kwargs = client.chat.completions.create.call_args.kwargs
    assert kwargs["max_completion_tokens"] >= 8000
    assert kwargs["reasoning_effort"] == "low"


def test_fenced_json_is_accepted():
    client = fake_client(fake_response("```json\n" + json.dumps(GOOD_ANALYSIS) + "\n```"))
    with mock.patch.object(ai_analysis, "_get_client", return_value=client):
        assert ai_analysis.analyze_decision({"decision": "x"}, [])["confidence_level"] == "Medium"


def test_truncated_output_is_retried():
    truncated = fake_response('{"risks": ["a"', finish="length")
    good = fake_response(json.dumps(GOOD_ANALYSIS))
    client = fake_client(truncated, good)

    with mock.patch.object(ai_analysis, "_get_client", return_value=client):
        result = ai_analysis.analyze_decision({"decision": "x"}, [])

    assert result["recommendation"] == "Proceed cautiously."
    assert client.chat.completions.create.call_count == 2


def test_gives_up_after_one_retry():
    bad = fake_response(json.dumps({"recommendation": ""}))
    client = fake_client(bad, bad)

    with mock.patch.object(ai_analysis, "_get_client", return_value=client):
        with pytest.raises(ai_analysis.AnalysisError):
            ai_analysis.analyze_decision({"decision": "x"}, [])
