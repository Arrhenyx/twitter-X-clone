import uuid
import jwt
from fastapi.testclient import TestClient
from backend.app.database import SessionLocal
from backend.app.main import app
from backend.app.models import User


def test_posts_persist_and_owner_check_is_enforced(monkeypatch):
    secret = "isolated-test-signing-key-32-bytes-minimum"
    monkeypatch.setenv("MANUS_PROJECT_ID", "test-project")
    monkeypatch.setenv("MANUS_JWT_SECRET", secret)
    monkeypatch.setenv("MANUS_OAUTH_PORTAL_URL", "https://oauth.invalid")
    monkeypatch.setenv("MANUS_OAUTH_API_URL", "https://api.invalid")
    with TestClient(app, base_url="https://testserver") as client:
        db = SessionLocal()
        owner = User(id=str(uuid.uuid4()), open_id="owner-"+uuid.uuid4().hex, username="owner_"+uuid.uuid4().hex[:8], display_name="Owner")
        other = User(id=str(uuid.uuid4()), open_id="other-"+uuid.uuid4().hex, username="other_"+uuid.uuid4().hex[:8], display_name="Other")
        db.add_all([owner, other]); db.commit(); db.close()

        def identify(user):
            token = jwt.encode({"appId":"test-project", "openId":user.open_id, "exp":9999999999}, secret, algorithm="HS256")
            client.cookies.set("webdev_app_session", token, path="/")
            client.cookies.set("twitclone_csrf", "test-csrf", path="/")

        identify(owner)
        created = client.post("/api/posts", json={"content":"Owned #persistence"}, headers={"X-CSRF-Token":"test-csrf"})
        assert created.status_code == 200, created.text
        post = created.json()["post"]
        assert post["content"] == "Owned #persistence"
        assert post["authorId"] == owner.id
        assert client.get("/api/posts").json()["posts"][0]["id"] == post["id"]
        client.cookies.clear()
        identify(other)
        denied = client.delete(f"/api/posts/{post['id']}", headers={"X-CSRF-Token":"test-csrf"})
        assert denied.status_code == 403
        assert client.get("/api/posts").json()["posts"][0]["id"] == post["id"]


def configure_auth(monkeypatch):
    monkeypatch.setenv("MANUS_PROJECT_ID", "test-project")
    monkeypatch.setenv("MANUS_JWT_SECRET", "isolated-test-signing-key-32-bytes-minimum")
    monkeypatch.setenv("MANUS_OAUTH_PORTAL_URL", "https://oauth.invalid")
    monkeypatch.setenv("MANUS_OAUTH_API_URL", "https://api.invalid")


def make_user(db, name, email=None):
    user = User(id=str(uuid.uuid4()), open_id=f"{name}-{uuid.uuid4().hex}", username=f"{name.lower()}_{uuid.uuid4().hex[:8]}", display_name=name, email=email)
    db.add(user); db.commit(); return user


def identify(client, user, *, app_id="test-project", exp=9999999999):
    token = jwt.encode({"appId": app_id, "openId": user.open_id, "exp": exp}, "isolated-test-signing-key-32-bytes-minimum", algorithm="HS256")
    client.cookies.set("webdev_app_session", token, path="/")


def test_csrf_and_jwt_validation_are_enforced(monkeypatch):
    configure_auth(monkeypatch)
    with TestClient(app, base_url="https://testserver") as client:
        first_csrf = client.get("/api/auth/csrf").json()["token"]
        assert client.get("/api/auth/csrf").json()["token"] == first_csrf
        rejected = client.post("/api/posts", json={"content":"Missing CSRF"})
        assert rejected.status_code == 403
        db = SessionLocal(); user = make_user(db, "Blocked"); db.close()
        identify(client, user, app_id="another-project")
        assert client.get("/api/auth/me").json()["user"] is None
        identify(client, user, exp=1)
        assert client.get("/api/auth/me").json()["user"] is None


def test_oauth_nonce_is_consumed_once(monkeypatch):
    import asyncio
    import json
    import base64
    from urllib.parse import parse_qs, urlsplit
    import backend.app.main as api_module

    configure_auth(monkeypatch)
    calls = []
    async def fake_oauth_post(path, payload):
        calls.append(path)
        if path == "ExchangeToken": return {"accessToken":"external-access-token"}
        return {"openId":"oauth-new-"+uuid.uuid4().hex, "name":"OAuth User", "email":"oauth@example.test"}
    monkeypatch.setattr(api_module, "oauth_post", fake_oauth_post)

    with TestClient(app, base_url="https://testserver") as client:
        csrf = client.get("/api/auth/csrf").json()["token"]
        headers = {"X-CSRF-Token": csrf}
        started = client.post("/api/auth/start", json={"origin":"https://testserver"}, headers=headers)
        assert started.status_code == 200, started.text
        state = parse_qs(urlsplit(started.json()["authorizationUrl"]).query)["state"][0]
        callback = {"code":"one-time-code", "state":state, "redirectUri":"https://testserver/auth/callback"}
        first = client.post("/api/auth/callback", json=callback, headers=headers)
        assert first.status_code == 200, first.text
        assert first.json()["user"]["handle"]
        assert calls == ["ExchangeToken", "GetUserInfo"]
        replay = client.post("/api/auth/callback", json=callback, headers=headers)
        assert replay.status_code == 403
        assert calls == ["ExchangeToken", "GetUserInfo"]


def test_suggestions_never_expose_email(monkeypatch):
    configure_auth(monkeypatch)
    with TestClient(app, base_url="https://testserver") as client:
        db = SessionLocal(); viewer = make_user(db, "Viewer"); make_user(db, "Suggested", "private@example.test"); db.close()
        identify(client, viewer)
        response = client.get("/api/users/suggestions")
        assert response.status_code == 200
        assert "private@example.test" not in response.text
        assert "email" not in response.json()["users"][0]
