import asyncio

import httpx

from app.main import app


def request(method, path, **kwargs):
    async def send():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def test_health_does_not_claim_ibm_connectivity():
    response = request("GET", "/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["watsonx_ai"] == "not_verified"
    assert response.json()["watsonx_orchestrate"] == "not_verified"


def test_cors_allows_local_frontend_and_rejects_other_origins():
    headers = {"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"}
    response = request("OPTIONS", "/api/health", headers=headers)
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    headers["Origin"] = "https://untrusted.example"
    response = request("OPTIONS", "/api/health", headers=headers)
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
