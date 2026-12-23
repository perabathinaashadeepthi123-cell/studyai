"""Authentication and security utilities (PBKDF2 hashing + HMAC JWT tokens)."""
import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Optional
from .config import SECRET_KEY, TOKEN_TTL_SECONDS
from .database import today_iso, utc_now_iso

PBKDF2_ITERATIONS = 120_000


def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    if not salt:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ITERATIONS,
    )
    return base64.b64encode(dk).decode("ascii"), salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    computed_hash, _ = hash_password(password, salt)
    return hmac.compare_digest(computed_hash, stored_hash)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode((segment + padding).encode("ascii"))


def create_token(user_id: int, email: str, role: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    now = int(time.time())
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "iat": now,
        "exp": now + TOKEN_TTL_SECONDS,
    }
    h_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    s_b64 = _b64url_encode(sig)
    return f"{h_b64}.{p_b64}.{s_b64}"


def verify_token(token: str) -> Optional[dict]:
    if not token or token.count(".") != 2:
        return None
    h_b64, p_b64, s_b64 = token.split(".")
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    expected_sig = hmac.new(SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    try:
        provided_sig = _b64url_decode(s_b64)
    except Exception:
        return None
    if not hmac.compare_digest(expected_sig, provided_sig):
        return None
    try:
        payload = json.loads(_b64url_decode(p_b64).decode("utf-8"))
    except Exception:
        return None
    if int(payload.get("exp", 0)) < int(time.time()):
        return None
    return payload


def sanitize_user(row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "grade_level": row["grade_level"],
        "learning_goal": row["learning_goal"],
        "daily_target_mins": row["daily_target_mins"],
        "streak_days": row["streak_days"],
        "xp_points": row["xp_points"],
        "last_active_date": row["last_active_date"],
        "avatar_color": row["avatar_color"],
        "created_at": row["created_at"],
    }


def touch_user_streak(conn, user_id: int) -> None:
    """Update streak days when user is active on a new day."""
    row = conn.execute(
        "SELECT streak_days, last_active_date FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    if not row:
        return
    today = today_iso()
    last = row["last_active_date"]
    if last == today:
        return
    streak = row["streak_days"] or 0
    if last:
        from datetime import date, timedelta
        try:
            last_dt = date.fromisoformat(last)
            today_dt = date.fromisoformat(today)
            if today_dt - last_dt == timedelta(days=1):
                streak += 1
            elif today_dt > last_dt:
                streak = 1
        except ValueError:
            streak = max(1, streak)
    else:
        streak = 1
    conn.execute(
        "UPDATE users SET streak_days = ?, last_active_date = ? WHERE id = ?",
        (streak, today, user_id),
    )


def log_activity(conn, user_id: int, activity_type: str, description: str, xp_delta: int = 0) -> None:
    conn.execute(
        """INSERT INTO study_activity (user_id, activity_type, description, xp_delta, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, activity_type, description, xp_delta, utc_now_iso()),
    )
    if xp_delta != 0:
        conn.execute(
            "UPDATE users SET xp_points = MAX(0, xp_points + ?) WHERE id = ?",
            (xp_delta, user_id),
        )
    touch_user_streak(conn, user_id)
