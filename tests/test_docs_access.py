import httpx
import pytest

from backend import main


async def _get(path):
    # ASGITransport does not run the lifespan, so no database is needed.
    transport = httpx.ASGITransport(app=main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.get(path)


@pytest.mark.parametrize("path", ["/openapi.json", "/docs", "/redoc"])
async def test_docs_are_hidden_without_the_key(monkeypatch, path):
    monkeypatch.setattr(main, "DOCS_SECRET", "docs-key")

    assert (await _get(path)).status_code == 404
    assert (await _get(f"{path}?key=wrong")).status_code == 404
    assert (await _get(f"{path}?key=docs-key")).status_code == 200


@pytest.mark.parametrize("path", ["/openapi.json", "/docs", "/redoc"])
async def test_docs_are_hidden_when_no_key_is_configured(monkeypatch, path):
    monkeypatch.setattr(main, "DOCS_SECRET", None)

    assert (await _get(path)).status_code == 404
    assert (await _get(f"{path}?key=")).status_code == 404
