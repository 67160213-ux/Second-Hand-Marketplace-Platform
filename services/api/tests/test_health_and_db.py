import pytest
from httpx import AsyncClient
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings


@pytest.mark.asyncio
async def test_health_check_endpoint(client: AsyncClient):
    """Verify that the health check returns 200 and expected metadata."""
    res = await client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["service"] == "2HandToYou"
    assert "environment" in data
    assert "ai_mode" in data


@pytest.mark.asyncio
async def test_openapi_schema_generated(client: AsyncClient):
    """Verify that the OpenAPI JSON specification is generated correctly."""
    res = await client.get("/api/v1/openapi.json")
    assert res.status_code == 200
    data = res.json()
    assert data["info"]["title"] == "2HandToYou"
    assert "/api/v1/auth/register" in data["paths"]
    assert "/api/v1/products" in data["paths"]
    assert "/api/v1/ai/estimate-price" in data["paths"]
    assert "/api/v1/chat/conversations" in data["paths"]


@pytest.mark.asyncio
async def test_database_connection_and_tables(db_session: AsyncSession):
    """Verify database connection and that core tables exist in schema."""
    # Test connection
    res = await db_session.execute(text("SELECT 1"))
    assert res.scalar() == 1

    # Verify tables reflection
    def get_tables(session):
        inspector = inspect(session.connection())
        return inspector.get_table_names()

    tables = await db_session.run_sync(get_tables)
    expected_core_tables = [
        "users",
        "user_roles",
        "user_profiles",
        "categories",
        "product_conditions",
        "products",
        "product_images",
        "orders",
        "conversations",
        "messages",
        "offers",
    ]
    for table in expected_core_tables:
        assert table in tables, f"Expected table '{table}' not found in database schema"
