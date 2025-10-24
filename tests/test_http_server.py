"""Tests for HTTP/SSE server functionality."""

import pytest
from starlette.testclient import TestClient
from arxiv_mcp_server.http_server import app


@pytest.fixture
def client():
    """Create a test client for the HTTP server."""
    return TestClient(app, raise_server_exceptions=False)


def test_app_exists():
    """Test that the app is created."""
    assert app is not None


def test_messages_endpoint_exists(client):
    """Test that the messages endpoint is accessible."""
    # POST to messages requires a session_id query parameter
    response = client.post("/messages")
    # Should return 400/422 for missing session_id, not 404
    assert response.status_code in [400, 422, 500]


def test_invalid_endpoint(client):
    """Test that invalid endpoints return 404."""
    response = client.get("/invalid")
    assert response.status_code == 404


def test_sse_endpoint_requires_get(client):
    """Test that SSE endpoint only accepts GET."""
    response = client.post("/sse")
    assert response.status_code == 405  # Method Not Allowed

