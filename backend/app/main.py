import base64, hashlib, hmac, json, os, re, secrets, uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, urlsplit
import httpx, jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session
from .database import engine, get_db
from .migrate import run_migrations
from .models import AppSession, Follow, Interaction, OAuthNonce, Post, Reply, User, utcnow_naive

SESSION_COOKIE = "webdev_app_session"
CSRF_COOKIE = "twitclone_csrf"
SESSION_DAYS = 14

@asynccontextmanager
async def lifespan(app: FastAPI):
    run_migrations()
    yield

app = FastAPI(title="Twitclone API", version="1.0.0", lifespan=lifespan)

class OAuthStart(BaseModel):
    origin: str

class OAuthCallback(BaseModel):
    code: str = Field(min_length=1, max_length=4096)
    state: str = Field(min_length=1, max_length=4096)
    redirectUri: str

class PostBody(BaseModel):
    content: str = Field(min_length=1, max_length=280)
    @field_validator("content")
    @classmethod
    def nonblank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Post text cannot be blank")
        return value

class SearchReply(BaseModel):
    content: str = Field(min_length=1, max_length=280)
    @field_validator("content")
    @classmethod
    def nonblank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Reply text cannot be blank")
        return value


def platform_config():
    keys = ("MANUS_PROJECT_ID", "MANUS_JWT_SECRET", "MANUS_OAUTH_PORTAL_URL", "MANUS_OAUTH_API_URL")
    values = {key: os.getenv(key) for key in keys}
    if any(not values[key] for key in keys):
        raise HTTPException(503, "Manus sign-in is not configured")
    return values


def csrf(request: Request, x_csrf_token: str | None = Header(default=None, alias="X-CSRF-Token")):
    cookie = request.cookies.get(CSRF_COOKIE)
    if not cookie or not x_csrf_token or not hmac.compare_digest(cookie, x_csrf_token):
        raise HTTPException(403, "CSRF validation failed")


def safe_origin(value: str):
    parsed = urlsplit(value)
    if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.path not in ("", "/") or parsed.query or parsed.fragment or parsed.username:
        raise HTTPException(400, "Invalid frontend origin")
    if parsed.scheme != "https" and parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise HTTPException(400, "HTTPS is required")
    return f"{parsed.scheme}://{parsed.netloc}"


def decode_state(encoded: str):
    try:
        padded = encoded + "=" * (-len(encoded) % 4)
        data = json.loads(base64.urlsafe_b64decode(padded.encode()))
        if not isinstance(data.get("nonce"), str) or not isinstance(data.get("redirectUri"), str):
            raise ValueError
        return data
    except Exception as exc:
        raise HTTPException(400, "Invalid OAuth state") from exc


def decode_platform_jwt(token: str):
    cfg = platform_config()
    try:
        claims = jwt.decode(token, cfg["MANUS_JWT_SECRET"], algorithms=["HS256"], options={"require": ["exp", "appId", "openId"]})
    except jwt.InvalidTokenError as exc:
        raise HTTPException(401, "Sign-in session is invalid") from exc
    if str(claims.get("appId")) != str(cfg["MANUS_PROJECT_ID"]):
        raise HTTPException(401, "Sign-in session is for another application")
    return claims


def handle_for(name: str, open_id: str, db: Session):
    stem = re.sub(r"[^a-z0-9_]", "", name.lower().replace(" ", "_"))[:24] or "user"
    candidate = stem
    if db.scalar(select(User.id).where(User.username == candidate)):
        candidate = f"{stem}_{hashlib.sha256(open_id.encode()).hexdigest()[:7]}"
    return candidate[:40]


def create_user(db: Session, info: dict):
    open_id = str(info.get("openId") or "")
    if not open_id:
        raise HTTPException(502, "Identity provider returned no account ID")
    user = db.scalar(select(User).where(User.open_id == open_id))
    if user:
        name = str(info.get("name") or user.display_name)[:100]
        email = str(info.get("email") or user.email or "")[:254] or None
        user.display_name, user.email = name, email
        db.commit()
        return user
    name = str(info.get("name") or "New user").strip()[:100] or "New user"
    user = User(id=str(uuid.uuid4()), open_id=open_id, username=handle_for(name, open_id, db), display_name=name, email=(str(info.get("email") or "")[:254] or None))
    db.add(user); db.commit(); db.refresh(user)
    return user

async def oauth_post(path: str, payload: dict):
    cfg = platform_config()
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(cfg["MANUS_OAUTH_API_URL"].rstrip("/") + "/webdev.v1.WebDevAuthPublicService/" + path, json=payload)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, "Manus sign-in service could not be reached") from exc

async def optional_user(request: Request, db: Session):
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    try:
        claims = decode_platform_jwt(token)
    except HTTPException:
        return None
    open_id = str(claims.get("openId"))
    user = db.scalar(select(User).where(User.open_id == open_id))
    if user is None:
        cfg = platform_config()
        info = await oauth_post("GetUserInfoWithJwt", {"jwtToken": token, "projectId": cfg["MANUS_PROJECT_ID"]})
        if str(info.get("openId")) != open_id:
            raise HTTPException(401, "Identity mismatch")
        user = create_user(db, info)
    sid = claims.get("sid")
    if sid:
        session = db.get(AppSession, str(sid))
        if not session or session.user_id != user.id or session.expires_at <= utcnow_naive():
            return None
    return user

async def require_user(request: Request, db: Session = Depends(get_db)):
    user = await optional_user(request, db)
    if user is None:
        raise HTTPException(401, "Sign in to continue")
    return user


def user_json(user: User):
    return {"id": user.id, "name": user.display_name, "handle": user.username, "initials": "".join(p[0] for p in user.display_name.split()[:2]).upper() or "U"}

def relative_time(value: datetime):
    seconds = max(0, int((utcnow_naive() - value).total_seconds()))
    if seconds < 60: return "now"
    if seconds < 3600: return f"{seconds // 60}m"
    if seconds < 86400: return f"{seconds // 3600}h"
    return f"{seconds // 86400}d"

def post_json(db: Session, post: Post, viewer: User):
    author = db.get(User, post.author_id)
    counts = {kind: db.scalar(select(func.count()).select_from(Interaction).where(Interaction.post_id == post.id, Interaction.kind == kind)) or 0 for kind in ("like", "repost", "bookmark")}
    mine = {kind: db.scalar(select(Interaction.id).where(Interaction.post_id == post.id, Interaction.user_id == viewer.id, Interaction.kind == kind).limit(1)) is not None for kind in counts}
    replies = db.execute(select(Reply, User).join(User, User.id == Reply.author_id).where(Reply.post_id == post.id).order_by(Reply.created_at.desc()).limit(2)).all()
    replies.reverse()
    following = author.id == viewer.id or db.scalar(select(Follow.follower_id).where(Follow.follower_id == viewer.id, Follow.followee_id == author.id).limit(1)) is not None
    tone = ("sky", "peach", "mint", "lavender", "rose")[hashlib.sha256(author.id.encode()).digest()[0] % 5]
    return {"id": post.id, "authorId": author.id, "name": author.display_name, "handle": author.username, "initials": user_json(author)["initials"], "avatarTone": tone, "content": post.content, "createdAt": relative_time(post.created_at), "comments": db.scalar(select(func.count()).select_from(Reply).where(Reply.post_id == post.id)) or 0, "reposts": counts["repost"], "likes": counts["like"], "views": 0, "liked": mine["like"], "reposted": mine["repost"], "bookmarked": mine["bookmark"], "following": following, "replies": [{"id": r.id, "authorName": u.display_name, "handle": u.username, "text": r.content} for r, u in replies]}

@app.get("/api/health")
def health():
    with engine.connect() as conn: conn.exec_driver_sql("SELECT 1")
    return {"status": "ok"}

@app.get("/api/auth/csrf")
def csrf_token(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    token = request.cookies.get(CSRF_COOKIE, "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        token = secrets.token_urlsafe(32)
    response.set_cookie(CSRF_COOKIE, token, max_age=3600, httponly=False, secure=True, samesite="none", path="/")
    return {"token": token}

@app.get("/api/auth/me")
async def me(request: Request, db: Session = Depends(get_db)):
    user = await optional_user(request, db)
    return {"user": user_json(user) if user else None}

@app.post("/api/auth/start", dependencies=[Depends(csrf)])
def auth_start(payload: OAuthStart, request: Request, response: Response, db: Session = Depends(get_db)):
    cfg = platform_config(); origin = safe_origin(payload.origin)
    request_origin = request.headers.get("origin")
    if request_origin and safe_origin(request_origin) != origin: raise HTTPException(403, "Origin mismatch")
    callback = origin + "/auth/callback"
    nonce = secrets.token_urlsafe(32)
    db.execute(delete(OAuthNonce).where(OAuthNonce.expires_at <= utcnow_naive()))
    db.add(OAuthNonce(id=hashlib.sha256(nonce.encode()).hexdigest(), expires_at=utcnow_naive() + timedelta(minutes=10))); db.commit()
    state = base64.urlsafe_b64encode(json.dumps({"redirectUri": callback, "nonce": nonce}, separators=(",", ":")).encode()).decode().rstrip("=")
    response.set_cookie("twitclone_oauth_nonce", nonce, max_age=600, httponly=True, secure=True, samesite="none", path="/api/auth/callback")
    auth_url = cfg["MANUS_OAUTH_PORTAL_URL"].rstrip("/") + "/app-auth?" + urlencode({"appId": cfg["MANUS_PROJECT_ID"], "redirectUri": callback, "state": state, "responseType": "code"})
    return {"authorizationUrl": auth_url}

@app.post("/api/auth/callback", dependencies=[Depends(csrf)])
async def auth_callback(payload: OAuthCallback, request: Request, response: Response, db: Session = Depends(get_db)):
    state = decode_state(payload.state)
    nonce = request.cookies.get("twitclone_oauth_nonce")
    if not nonce or not hmac.compare_digest(nonce, state["nonce"]): raise HTTPException(403, "OAuth state validation failed")
    callback = state["redirectUri"]
    callback_parts = urlsplit(callback)
    origin = safe_origin(f"{callback_parts.scheme}://{callback_parts.netloc}")
    if callback_parts.path != "/auth/callback" or callback_parts.query or callback_parts.fragment or payload.redirectUri != callback: raise HTTPException(400, "Invalid callback URL")
    request_origin = request.headers.get("origin")
    if request_origin and safe_origin(request_origin) != origin: raise HTTPException(403, "Origin mismatch")
    consumed = db.execute(delete(OAuthNonce).where(OAuthNonce.id == hashlib.sha256(nonce.encode()).hexdigest(), OAuthNonce.expires_at > utcnow_naive()))
    db.commit()
    if consumed.rowcount != 1: raise HTTPException(403, "OAuth state was already used or expired")
    cfg = platform_config()
    exchanged = await oauth_post("ExchangeToken", {"clientId": cfg["MANUS_PROJECT_ID"], "grantType": "authorization_code", "code": payload.code, "redirectUri": callback})
    access = exchanged.get("accessToken")
    if not access: raise HTTPException(502, "Sign-in service returned no access token")
    info = await oauth_post("GetUserInfo", {"accessToken": access})
    user = create_user(db, info)
    sid = str(uuid.uuid4()); expires = utcnow_naive() + timedelta(days=SESSION_DAYS)
    db.add(AppSession(id=sid, user_id=user.id, expires_at=expires)); db.commit()
    token = jwt.encode({"appId": cfg["MANUS_PROJECT_ID"], "openId": user.open_id, "sid": sid, "iat": datetime.now(timezone.utc), "exp": expires.replace(tzinfo=timezone.utc)}, cfg["MANUS_JWT_SECRET"], algorithm="HS256")
    response.set_cookie(SESSION_COOKIE, token, max_age=SESSION_DAYS * 86400, httponly=True, secure=True, samesite="none", path="/")
    response.delete_cookie("twitclone_oauth_nonce", path="/api/auth/callback", secure=True, samesite="none")
    return {"user": user_json(user)}

@app.post("/api/auth/logout", dependencies=[Depends(csrf)])
async def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        try:
            claims = decode_platform_jwt(token)
            if claims.get("sid"):
                session = db.get(AppSession, str(claims["sid"]))
                if session: db.delete(session); db.commit()
        except HTTPException: pass
    response.delete_cookie(SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="none")
    return {"ok": True}

@app.get("/api/posts")
def list_posts(user: User = Depends(require_user), db: Session = Depends(get_db), q: str | None = Query(default=None, max_length=100), following_only: bool = False, bookmarks: bool = False, profile_only: bool = False):
    stmt = select(Post)
    if bookmarks:
        stmt = stmt.join(Interaction, Interaction.post_id == Post.id).where(Interaction.user_id == user.id, Interaction.kind == "bookmark")
    elif profile_only:
        stmt = stmt.where(Post.author_id == user.id)
    elif following_only:
        followed = select(Follow.followee_id).where(Follow.follower_id == user.id)
        stmt = stmt.where(or_(Post.author_id == user.id, Post.author_id.in_(followed)))
    if q:
        term = f"%{q.strip().lower()}%"
        stmt = stmt.join(User, User.id == Post.author_id).where(or_(func.lower(Post.content).like(term), func.lower(User.display_name).like(term), func.lower(User.username).like(term)))
    posts = db.scalars(stmt.order_by(Post.created_at.desc()).limit(80)).all()
    return {"posts": [post_json(db, post, user) for post in posts]}

@app.post("/api/posts", dependencies=[Depends(csrf)])
def create_post(payload: PostBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = Post(id=str(uuid.uuid4()), author_id=user.id, content=payload.content)
    db.add(post); db.commit(); db.refresh(post)
    return {"post": post_json(db, post, user)}

@app.delete("/api/posts/{post_id}", dependencies=[Depends(csrf)])
def delete_post(post_id: str, user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = db.get(Post, post_id)
    if not post: raise HTTPException(404, "Post not found")
    if post.author_id != user.id: raise HTTPException(403, "You can only delete your own posts")
    db.delete(post); db.commit(); return {"ok": True}

@app.post("/api/posts/{post_id}/reply", dependencies=[Depends(csrf)])
def create_reply(post_id: str, payload: SearchReply, user: User = Depends(require_user), db: Session = Depends(get_db)):
    if not db.get(Post, post_id): raise HTTPException(404, "Post not found")
    reply = Reply(id=str(uuid.uuid4()), post_id=post_id, author_id=user.id, content=payload.content)
    db.add(reply); db.commit(); return {"ok": True}

@app.post("/api/posts/{post_id}/{kind}", dependencies=[Depends(csrf)])
def toggle(post_id: str, kind: str, user: User = Depends(require_user), db: Session = Depends(get_db)):
    if kind not in {"like", "repost", "bookmark"}: raise HTTPException(404, "Unknown action")
    if not db.get(Post, post_id): raise HTTPException(404, "Post not found")
    item = db.scalar(select(Interaction).where(Interaction.user_id == user.id, Interaction.post_id == post_id, Interaction.kind == kind))
    if item: db.delete(item); active = False
    else: db.add(Interaction(id=str(uuid.uuid4()), user_id=user.id, post_id=post_id, kind=kind)); active = True
    db.commit()
    count = db.scalar(select(func.count()).select_from(Interaction).where(Interaction.post_id == post_id, Interaction.kind == kind)) or 0
    return {"active": active, "count": count}

@app.get("/api/users/suggestions")
def suggestions(user: User = Depends(require_user), db: Session = Depends(get_db)):
    followed = select(Follow.followee_id).where(Follow.follower_id == user.id)
    people = db.scalars(select(User).where(User.id != user.id, User.id.not_in(followed)).order_by(User.created_at.desc()).limit(5)).all()
    return {"users": [user_json(person) for person in people]}

@app.post("/api/users/{user_id}/follow", dependencies=[Depends(csrf)])
def follow(user_id: str, user: User = Depends(require_user), db: Session = Depends(get_db)):
    if user_id == user.id: raise HTTPException(400, "You cannot follow yourself")
    if not db.get(User, user_id): raise HTTPException(404, "User not found")
    row = db.get(Follow, (user.id, user_id))
    if row: db.delete(row); active = False
    else: db.add(Follow(follower_id=user.id, followee_id=user_id)); active = True
    db.commit(); return {"following": active}

@app.get("/api/trends")
def trends(user: User = Depends(require_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Post.content).order_by(Post.created_at.desc()).limit(500)).all()
    counts = {}
    for text in rows:
        for tag in re.findall(r"(?<!\w)#[\w]{2,30}", text, flags=re.UNICODE): counts[tag] = counts.get(tag, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0].lower()))[:6]
    return {"trends": [{"tag": tag, "posts": count} for tag, count in ranked]}
