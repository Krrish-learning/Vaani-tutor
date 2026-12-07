import pytest
from fastapi.testclient import TestClient

from app.core.db import init_db
from app.main import app


@pytest.fixture()
def client() -> TestClient:
    # Lifespan creates tables; context manager runs startup/shutdown.
    with TestClient(app) as test_client:
        init_db()
        yield test_client
