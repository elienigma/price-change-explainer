import sys
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from ai_provider import generate_response,get_provider

def test_default(monkeypatch):
    monkeypatch.delenv('LLM_PROVIDER',raising=False)
    assert get_provider()=='fake'
    assert 'No external AI request' in generate_response('test')

def test_invalid_provider():
    with pytest.raises(RuntimeError,match='Unsupported'): generate_response('test',provider='invalid')

def test_missing_key(monkeypatch):
    monkeypatch.setitem(sys.modules,'openai',SimpleNamespace(OpenAI=Mock()))
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    with pytest.raises(RuntimeError,match='missing'): generate_response('test',provider='openai')
@pytest.mark.parametrize('status',['completed','incomplete'])
def test_mock_response(monkeypatch,status):
    client=Mock(); client.responses.create.return_value=SimpleNamespace(status=status,output_text='mock report')
    monkeypatch.setitem(sys.modules,'openai',SimpleNamespace(OpenAI=Mock(return_value=client)))
    monkeypatch.setenv('OPENAI_API_KEY','dummy-test-key'); monkeypatch.setenv('OPENAI_MODEL','test-model')
    if status=='completed': assert generate_response('test',provider='openai')=='mock report'
    else:
        with pytest.raises(RuntimeError,match='Incomplete'): generate_response('test',provider='openai')
    client.responses.create.assert_called_once_with(model='test-model',input='test',store=False,max_output_tokens=12000)


@pytest.mark.parametrize("value", [None, "", "  \n", 123])
def test_empty_response(monkeypatch, value):
    client=Mock(); client.responses.create.return_value=SimpleNamespace(status="completed",output_text=value)
    monkeypatch.setitem(sys.modules,"openai",SimpleNamespace(OpenAI=Mock(return_value=client)))
    monkeypatch.setenv("OPENAI_API_KEY","dummy")
    with pytest.raises(RuntimeError,match="Empty"):
        generate_response("test",provider="openai")

@pytest.mark.parametrize("name,expected", [("APITimeoutError","timed out"),("AuthenticationError","authentication"),("RateLimitError","quota"),("APIConnectionError","connect"),("PermissionDeniedError","denied"),("OtherError","request failed")])
def test_safe_errors(monkeypatch,name,expected):
    client=Mock(); client.responses.create.side_effect=type(name,(Exception,),{})("SECRET_TEST_VALUE")
    monkeypatch.setitem(sys.modules,"openai",SimpleNamespace(OpenAI=Mock(return_value=client)))
    monkeypatch.setenv("OPENAI_API_KEY","dummy")
    with pytest.raises(RuntimeError,match=expected) as error:
        generate_response("test",provider="openai")
    assert "SECRET_TEST_VALUE" not in str(error.value)
