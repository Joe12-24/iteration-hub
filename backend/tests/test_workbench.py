import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.models import BadcaseCase
from app.db.session import Base, get_db
from app.main import app
from app.services.workbench_workflow import validate_transition


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_workflow_validation():
    validate_transition("pending_gaoju", "pending_jinjing")
    with pytest.raises(ValueError):
        validate_transition("closed", "pending_gaoju")


def test_create_save_and_transition(client):
    db = next(client.app.dependency_overrides[get_db]())
    case = BadcaseCase(
        external_key="test-001",
        source_type="diss",
        status="pending_gaoju",
        assignee="gaoju",
        ask_content="测试问题",
    )
    db.add(case)
    db.commit()
    db.refresh(case)

    res = client.get(f"/api/workbench/cases/{case.id}")
    assert res.status_code == 200
    assert res.json()["ask_content"] == "测试问题"

    res = client.put(
        f"/api/workbench/cases/{case.id}",
        json={"faq_draft": "Q: 测试\nA: 答案", "workflow_note": "本地编辑"},
    )
    assert res.status_code == 200
    assert "答案" in res.json()["faq_draft"]

    res = client.post(
        f"/api/workbench/cases/{case.id}/transition",
        json={"action": "to_jinjing", "operator": "gaoju", "note": "意图问题"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "pending_jinjing"
    assert body["assignee"] == "jinjing"
    assert len(body["transitions"]) >= 2

    res = client.get("/api/workbench/stats")
    assert res.status_code == 200
    assert res.json()["total"] == 1


def test_mine_pending_only_shows_assignee(client):
    db = next(client.app.dependency_overrides[get_db]())
    for ext, assignee in [("a1", "gaoju"), ("a2", "jinjing")]:
        db.add(
            BadcaseCase(
                external_key=ext,
                source_type="diss",
                status="pending_gaoju",
                assignee=assignee,
                ask_content=f"case-{ext}",
            )
        )
    db.commit()

    res = client.get(
        "/api/workbench/mine",
        params={"scope": "pending"},
        headers={"Authorization": "Bearer stub-token-gaoju"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 1
    assert body["items"][0]["external_key"] == "a1"


def test_mine_done_after_close(client):
    db = next(client.app.dependency_overrides[get_db]())
    case = BadcaseCase(
        external_key="done-1",
        source_type="diss",
        status="pending_gaoju",
        assignee="gaoju",
        ask_content="关闭测试",
    )
    db.add(case)
    db.commit()
    db.refresh(case)

    client.post(
        f"/api/workbench/cases/{case.id}/transition",
        json={"action": "to_jinjing", "operator": "gaoju", "note": "转出"},
        headers={"Authorization": "Bearer stub-token-gaoju"},
    )
    client.post(
        f"/api/workbench/cases/{case.id}/transition",
        json={"action": "close", "operator": "gaoju", "note": "测试关单"},
    )

    res = client.get(
        "/api/workbench/mine",
        params={"scope": "handled"},
        headers={"Authorization": "Bearer stub-token-gaoju"},
    )
    assert res.status_code == 200
    assert res.json()["total"] >= 1
