import pytest
from unittest.mock import patch
from uuid import uuid4
from cormak_video import Client, CormakError, image


@pytest.fixture
def client():
    return Client("ck_live_" + "0" * 64)


def test_key():
    with pytest.raises(ValueError):
        Client("bad")


def test_image(tmp_path):
    path = tmp_path / "file"
    path.write_bytes(b"bad")
    with pytest.raises(ValueError):
        image(path)
    path.write_bytes(b"\xff\xd8\xff")
    assert image(path)["mime_type"] == "image/jpeg"


def test_budget(client):
    with patch.object(
        client, "_call", return_value={"credits": 25, "currency": "ai_credits"}
    ) as call:
        with pytest.raises(CormakError, match="quote_changed"):
            client.submit(request_id=uuid4(), max_credits=1)
        assert call.call_count == 1


def test_submit(client):
    uid = str(uuid4())
    with patch.object(
        client,
        "_call",
        side_effect=[{"credits": 1, "currency": "ai_credits"}, {"id": "job"}],
    ) as call:
        assert client.submit(request_id=uid, max_credits=1)["id"] == "job"
        assert call.call_args.args[1]["request_id"] == uid
        assert call.call_args.args[0] == "/videos"


def test_poll(client):
    out = {"url": "https://example.org/file"}
    with patch.object(
        client,
        "_call",
        side_effect=[
            {"kind": "video", "status": s, "output": out}
            for s in ("running", "complete")
        ],
    ):
        assert client.wait(uuid4(), interval=0.001) == out


def test_failure(client):
    with patch.object(
        client,
        "status",
        return_value={"status": "failed", "error": {"code": "generation_failed"}},
    ):
        with pytest.raises(CormakError, match="generation_failed"):
            client.wait(uuid4())
    with pytest.raises(TimeoutError):
        client.wait(uuid4(), timeout=0)


def test_auth(client):
    with patch("cormak_video.HTTPSConnection") as conn:
        response = conn.return_value.getresponse.return_value
        response.status = 401
        response.read.return_value = b'{"error":{"code":"invalid_api_key"}}'
        with pytest.raises(CormakError, match="invalid_api_key"):
            client.account()
        assert conn.return_value.request.call_args.args[3]["Authorization"].startswith(
            "Bearer "
        )
