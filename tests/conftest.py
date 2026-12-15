import pytest

from backend import app


@pytest.fixture()
def client():
    return app.test_client()
