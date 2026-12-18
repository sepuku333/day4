import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool
from app.core.database import Base, get_db
import app.core.database as core_db
from app.main import app

test_engine = create_async_engine("sqlite+aiosqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestSession = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with TestSession() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db
core_db.AsyncSessionLocal = TestSession

@pytest.mark.asyncio
async def test_full_acceptance():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        assert (await c.post("/api/users/register", json={"email": "c@ex.com", "password": "1234", "full_name": "Client", "role": "client"})).status_code == 201
        r_ag = await c.post("/api/users/register", json={"email": "a@ex.com", "password": "1234", "full_name": "Agent", "role": "agent"})
        ag_id = r_ag.json()["id"]
        tok_c = (await c.post("/api/users/login", json={"email": "c@ex.com", "password": "1234"})).json()["access_token"]
        t_res = await c.post("/api/tickets", headers={"Authorization": f"Bearer {tok_c}"}, json={"title": "DB Down", "priority": "high"})
        assert t_res.status_code == 201
        tid = t_res.json()["id"]
        assert (await c.get(f"/api/sla/tickets/{tid}", headers={"Authorization": f"Bearer {tok_c}"})).status_code == 200
        tok_a = (await c.post("/api/users/login", json={"email": "a@ex.com", "password": "1234"})).json()["access_token"]
        h_a = {"Authorization": f"Bearer {tok_a}"}
        assert (await c.patch(f"/api/tickets/{tid}/assign", headers=h_a, json={"assignee_id": ag_id})).status_code == 200
        assert (await c.patch(f"/api/tickets/{tid}/status", headers=h_a, json={"status": "in_progress"})).status_code == 200
        n_res = await c.get("/api/notifications", headers=h_a)
        assert len(n_res.json()) >= 1
