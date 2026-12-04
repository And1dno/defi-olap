from fastapi.testclient import TestClient

from api.deps import get_current_user
from api.main import app
from api.schemas import TokenData

client = TestClient(app)


# Переопределяем зависимость авторизации, чтобы тесты не ходили в Postgres
def mock_get_current_user():
    return TokenData(username="test_user", role="analyst")


app.dependency_overrides[get_current_user] = mock_get_current_user


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_protocols():
    response = client.get("/protocols")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "slug" in data[0]


def test_get_tvl():
    response = client.get("/tvl/aave?start_date=2026-11-20&end_date=2026-11-26")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "aave"
    assert "points" in data
    assert len(data["points"]) > 0


def test_compare():
    response = client.get(
        "/compare?slugs=aave,uniswap&metric=tvl&start_date=2026-11-20&end_date=2026-11-26"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["metric"] == "tvl"
    assert "aave" in data["series"]
    assert "uniswap" in data["series"]
