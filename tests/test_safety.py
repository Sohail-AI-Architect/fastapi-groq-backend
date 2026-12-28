from unittest.mock import patch

from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


def test_origin_and_validation():
    result = client.post("/chat", headers={"origin": "https://other.invalid"}, json={"message": ""})
    assert result.status_code == 422
    assert "access-control-allow-origin" not in result.headers


def test_opaque_error_and_quota(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-only")
    main.recent.clear()
    with patch("main.Groq", side_effect=RuntimeError("private diagnostic")):
        result = client.post("/chat", json={"message": "tea"})
        assert result.status_code == 502
        assert "private diagnostic" not in result.text
        assert result.json()["detail"]["request_id"]
        for _ in range(9):
            client.post("/chat", json={"message": "tea"})
        assert client.post("/chat", json={"message": "tea"}).status_code == 429
