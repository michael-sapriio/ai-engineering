import httpx
from llm_client import ChatMessage, OllamaClient


def test_chat_parses_response():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "message": {"role": "assistant", "content": "hello"},
                "prompt_eval_count": 5,
                "eval_count": 2,
            },
        )

    client = OllamaClient(model="test", transport=httpx.MockTransport(handler))
    resp = client.chat([ChatMessage("user", "hi")])
    assert resp.text == "hello"
    assert resp.prompt_tokens == 5
    assert resp.completion_tokens == 2
