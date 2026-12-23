"""REST API route handlers for StudyAI."""
import json
import re
from collections import defaultdict
from .ai_engine import solve_doubt
from .auth import (
    create_token,
    hash_password,
    log_activity,
    sanitize_user,
    verify_password,
    verify_token,
)
from .database import get_db, today_iso, utc_now_iso
from .recommendations import build_recommendations


class APIError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "subject"


def _require_auth(headers, role: str | None = None) -> dict:
    auth_header = headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise APIError(401, "Authentication required. Please log in.")
    token = auth_header[7:].strip()
    payload = verify_token(token)
    if not payload:
        raise APIError(401, "Invalid or expired session token. Please log in again.")
    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (payload["sub"],)).fetchone()
    if not user:
        raise APIError(401, "Account not found.")
    if role and user["role"] != role:
        raise APIError(403, "Administrator access required.")
    return dict(user)


def handle_api(method: str, path: str, query: dict, body: dict, headers) -> tuple[int, dict]:
    try:
        return _dispatch(method, path, query, body, headers)
    except APIError as exc:
        return exc.status, {"error": exc.message}


def _dispatch(method: str, path: str, query: dict, body: dict, headers) -> tuple[int, dict]:
    parts = [p for p in path.strip("/").split("/") if p]
    # parts[0] == 'api'
    sub = parts[1:]

    # --- Health ---
    if method == "GET" and sub == ["health"]:
        return 200, {"status": "ok", "service": "StudyAI API", "time": utc_now_iso()}

    # --- Auth ---
    if method == "POST" and sub == ["auth", "register"]:
        return _register(body)
    if method == "POST" and sub == ["auth", "login"]:
        return _login(body)
    if method == "GET" and sub == ["auth", "me"]:
        user = _require_auth(headers)
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
        return 200, {"user": sanitize_user(row)}
    if method == "PUT" and sub == ["auth", "profile"]:
        user = _require_auth(headers)
        return _update_profile(user["id"], body)

    # --- Public stats for landing page ---
    if method == "GET" and sub == ["public", "stats"]:
        with get_db() as conn:
            return 200, {
                "subjects": conn.execute("SELECT COUNT(*) FROM subjects").fetchone()[0],
                "materials": conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0],
                "quizzes": conn.execute("SELECT COUNT(*) FROM quizzes").fetchone()[0],
                "questions": conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
                "students": conn.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0],
            }

    # --- Student Dashboard / Recs / Progress / Leaderboard ---
    if method == "GET" and sub == ["dashboard"]:
        user = _require_auth(headers)
        return _get_dashboard(user["id"])
    if method == "GET" and sub == ["recommendations"]:
        user = _require_auth(headers)
        with get_db() as conn:
            return 200, build_recommendations(conn, user["id"])
    if method == "GET" and sub == ["progress"]:
        user = _require_auth(headers)
        return _get_progress(user["id"])
    if method == "GET" and sub == ["leaderboard"]:
        _require_auth(headers)
        return _get_leaderboard()

    # --- Subjects & Materials ---
    if method == "GET" and sub == ["subjects"]:
        user = _require_auth(headers)
        return _list_subjects(user["id"])
    if method == "GET" and sub == ["materials"]:
        user = _require_auth(headers)
        return _list_materials(user["id"], query)
    if method == "GET" and len(sub) == 2 and sub[0] == "materials" and sub[1].isdigit():
        user = _require_auth(headers)
        return _get_material(user["id"], int(sub[1]))
    if method == "POST" and len(sub) == 3 and sub[0] == "materials" and sub[1].isdigit():
        user = _require_auth(headers)
        mid = int(sub[1])
        if sub[2] == "toggle-complete":
            return _toggle_material_flag(user["id"], mid, "completed")
        if sub[2] == "toggle-bookmark":
            return _toggle_material_flag(user["id"], mid, "bookmarked")

    # --- Quizzes & Attempts ---
    if method == "GET" and sub == ["quizzes"]:
        user = _require_auth(headers)
        return _list_quizzes(user["id"], query)
    if method == "GET" and len(sub) == 2 and sub[0] == "quizzes" and sub[1].isdigit():
        _require_auth(headers)
        return _get_quiz(int(sub[1]))
    if method == "POST" and len(sub) == 3 and sub[0] == "quizzes" and sub[1].isdigit() and sub[2] == "submit":
        user = _require_auth(headers)
        return _submit_quiz(user["id"], int(sub[1]), body)
    if method == "GET" and sub == ["attempts"]:
        user = _require_auth(headers)
        return _list_attempts(user["id"])
    if method == "GET" and len(sub) == 2 and sub[0] == "attempts" and sub[1].isdigit():
        user = _require_auth(headers)
        return _get_attempt(user, int(sub[1]))

    # --- AI Doubt Solver ---
    if method == "GET" and sub == ["doubts", "sessions"]:
        user = _require_auth(headers)
        return _list_doubt_sessions(user["id"])
    if method == "POST" and sub == ["doubts", "sessions"]:
        user = _require_auth(headers)
        return _create_doubt_session(user["id"], body)
    if method == "GET" and len(sub) == 3 and sub[:2] == ["doubts", "sessions"] and sub[2].isdigit():
        user = _require_auth(headers)
        return _get_doubt_session(user["id"], int(sub[2]))
    if method == "DELETE" and len(sub) == 3 and sub[:2] == ["doubts", "sessions"] and sub[2].isdigit():
        user = _require_auth(headers)
        return _delete_doubt_session(user["id"], int(sub[2]))
    if method == "POST" and sub == ["doubts", "ask"]:
        user = _require_auth(headers)
        return _ask_doubt(user["id"], body)
    if method == "POST" and len(sub) == 4 and sub[:2] == ["doubts", "messages"] and sub[2].isdigit() and sub[3] == "feedback":
        user = _require_auth(headers)
        return _doubt_feedback(user["id"], int(sub[2]), body)

    # --- Admin APIs (RBAC protected) ---
    if sub and sub[0] == "admin":
        admin = _require_auth(headers, role="admin")
        return _handle_admin(method, sub[1:], body, admin)

    raise APIError(404, f"Endpoint not found: {method} {path}")


# ======================== AUTH ========================

def _register(body: dict) -> tuple[int, dict]:
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    grade_level = (body.get("grade_level") or "Undergraduate").strip()[:80]
    learning_goal = (body.get("learning_goal") or "Master core subjects & ace assessments").strip()[:200]

    if len(name) < 2:
        raise APIError(400, "Full name must be at least 2 characters.")
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise APIError(400, "Please enter a valid email address.")
    if len(password) < 6:
        raise APIError(400, "Password must be at least 6 characters.")

    colors = ["#6366f1", "#8b5cf6", "#06b6d4", "#10b981", "#f59e0b", "#f43f5e"]
    avatar_color = colors[sum(ord(c) for c in email) % len(colors)]
    pw_hash, salt = hash_password(password)
    now = utc_now_iso()

    with get_db() as conn:
        exists = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if exists:
            raise APIError(409, "An account with this email already exists.")
        cur = conn.execute(
            """INSERT INTO users
               (name, email, password_hash, salt, role, grade_level, learning_goal,
                daily_target_mins, streak_days, xp_points, last_active_date, avatar_color, created_at)
               VALUES (?, ?, ?, ?, 'student', ?, ?, 45, 1, 50, ?, ?, ?)""",
            (name, email, pw_hash, salt, grade_level, learning_goal, today_iso(), avatar_color, now),
        )
        uid = cur.lastrowid
        log_activity(conn, uid, "milestone", "Joined StudyAI — welcome aboard!", 0)
        user_row = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()

    token = create_token(user_row["id"], user_row["email"], user_row["role"])
    return 201, {"token": token, "user": sanitize_user(user_row)}


def _login(body: dict) -> tuple[int, dict]:
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    if not email or not password:
        raise APIError(400, "Email and password are required.")

    with get_db() as conn:
        user_row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user_row or not verify_password(password, user_row["password_hash"], user_row["salt"]):
            raise APIError(401, "Invalid email or password.")
        token = create_token(user_row["id"], user_row["email"], user_row["role"])
        return 200, {"token": token, "user": sanitize_user(user_row)}


def _update_profile(user_id: int, body: dict) -> tuple[int, dict]:
    name = (body.get("name") or "").strip()
    grade_level = (body.get("grade_level") or "").strip()[:80]
    learning_goal = (body.get("learning_goal") or "").strip()[:200]
    daily_target = body.get("daily_target_mins")
    avatar_color = (body.get("avatar_color") or "").strip()

    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            raise APIError(404, "User not found.")
        new_name = name if len(name) >= 2 else row["name"]
        new_grade = grade_level or row["grade_level"]
        new_goal = learning_goal or row["learning_goal"]
        new_target = row["daily_target_mins"]
        if daily_target is not None:
            try:
                new_target = max(10, min(300, int(daily_target)))
            except (TypeError, ValueError):
                raise APIError(400, "Daily target must be a number of minutes.")
        new_color = avatar_color if re.match(r"^#[0-9a-fA-F]{6}$", avatar_color) else row["avatar_color"]
        conn.execute(
            """UPDATE users SET name=?, grade_level=?, learning_goal=?, daily_target_mins=?, avatar_color=?
               WHERE id=?""",
            (new_name, new_grade, new_goal, new_target, new_color, user_id),
        )
        updated = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return 200, {"user": sanitize_user(updated)}


# ======================== DASHBOARD / PROGRESS ========================

def _get_dashboard(user_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        user_row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        total_mats = conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0]
        done_mats = conn.execute(
            "SELECT COUNT(*) FROM material_progress WHERE user_id = ? AND completed = 1", (user_id,)
        ).fetchone()[0]
        bookmarked_mats = conn.execute(
            "SELECT COUNT(*) FROM material_progress WHERE user_id = ? AND bookmarked = 1", (user_id,)
        ).fetchone()[0]
        attempt_stats = conn.execute(
            """SELECT COUNT(*) AS cnt, AVG(score_pct) AS avg_score, MAX(score_pct) AS best_score,
                      SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) AS passed_cnt
               FROM quiz_attempts WHERE user_id = ?""",
            (user_id,),
        ).fetchone()
        doubts_count = conn.execute(
            """SELECT COUNT(*) FROM doubt_messages dm
               JOIN doubt_sessions ds ON ds.id = dm.session_id
               WHERE ds.user_id = ? AND dm.sender = 'student'""",
            (user_id,),
        ).fetchone()[0]
        recent_attempts = conn.execute(
            """SELECT qa.id, qa.quiz_id, qa.score_pct, qa.correct_count, qa.total_questions,
                      qa.passed, qa.xp_earned, qa.created_at, q.title AS quiz_title,
                      s.name AS subject_name, s.color AS subject_color
               FROM quiz_attempts qa
               JOIN quizzes q ON q.id = qa.quiz_id
               JOIN subjects s ON s.id = q.subject_id
               WHERE qa.user_id = ?
               ORDER BY qa.created_at DESC
               LIMIT 6""",
            (user_id,),
        ).fetchall()
        activity = conn.execute(
            """SELECT id, activity_type, description, xp_delta, created_at
               FROM study_activity WHERE user_id = ?
               ORDER BY created_at DESC LIMIT 8""",
            (user_id,),
        ).fetchall()
        rec_data = build_recommendations(conn, user_id)

        return 200, {
            "user": sanitize_user(user_row),
            "stats": {
                "materials_completed": done_mats,
                "materials_total": total_mats,
                "bookmarked_count": bookmarked_mats,
                "quizzes_taken": attempt_stats["cnt"] or 0,
                "quizzes_passed": attempt_stats["passed_cnt"] or 0,
                "avg_score": round(attempt_stats["avg_score"] or 0, 1),
                "best_score": round(attempt_stats["best_score"] or 0, 1),
                "doubts_asked": doubts_count,
                "streak_days": user_row["streak_days"],
                "xp_points": user_row["xp_points"],
            },
            "recent_attempts": [dict(r) for r in recent_attempts],
            "activity": [dict(a) for a in activity],
            "recommendations": rec_data["recommendations"][:6],
            "weak_topics": rec_data["weak_topics"],
            "subject_mastery": rec_data["subject_mastery"],
            "summary_insight": rec_data["summary_insight"],
        }


def _get_progress(user_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        attempts = conn.execute(
            """SELECT qa.*, q.title AS quiz_title, q.difficulty, q.passing_score,
                      s.name AS subject_name, s.color AS subject_color
               FROM quiz_attempts qa
               JOIN quizzes q ON q.id = qa.quiz_id
               JOIN subjects s ON s.id = q.subject_id
               WHERE qa.user_id = ?
               ORDER BY qa.created_at ASC""",
            (user_id,),
        ).fetchall()
        rec_data = build_recommendations(conn, user_id)
        trend = [
            {
                "attempt_id": a["id"],
                "label": a["quiz_title"][:20],
                "quiz_title": a["quiz_title"],
                "subject_name": a["subject_name"],
                "subject_color": a["subject_color"],
                "score_pct": round(a["score_pct"], 1),
                "passed": bool(a["passed"]),
                "date": a["created_at"][:10],
            }
            for a in attempts
        ]
        # Topic accuracy breakdown
        topic_map = defaultdict(lambda: {"correct": 0, "total": 0})
        for a in attempts:
            try:
                ans_list = json.loads(a["answers_json"] or "[]")
            except Exception:
                ans_list = []
            for ans in ans_list:
                tag = ans.get("topic_tag") or "General"
                topic_map[tag]["total"] += 1
                if ans.get("is_correct"):
                    topic_map[tag]["correct"] += 1
        topics = [
            {
                "topic": k,
                "correct": v["correct"],
                "total": v["total"],
                "accuracy_pct": round((v["correct"] / v["total"]) * 100, 1) if v["total"] else 0,
            }
            for k, v in topic_map.items()
        ]
        topics.sort(key=lambda x: x["accuracy_pct"])

        return 200, {
            "score_trend": trend,
            "subject_mastery": rec_data["subject_mastery"],
            "topic_accuracy": topics,
            "weak_topics": rec_data["weak_topics"],
            "attempts": [
                {
                    "id": a["id"],
                    "quiz_id": a["quiz_id"],
                    "quiz_title": a["quiz_title"],
                    "subject_name": a["subject_name"],
                    "subject_color": a["subject_color"],
                    "difficulty": a["difficulty"],
                    "score_pct": round(a["score_pct"], 1),
                    "correct_count": a["correct_count"],
                    "total_questions": a["total_questions"],
                    "time_taken_secs": a["time_taken_secs"],
                    "xp_earned": a["xp_earned"],
                    "passed": bool(a["passed"]),
                    "created_at": a["created_at"],
                }
                for a in reversed(attempts)
            ],
        }


def _get_leaderboard() -> tuple[int, dict]:
    with get_db() as conn:
        rows = conn.execute(
            """SELECT u.id, u.name, u.grade_level, u.xp_points, u.streak_days, u.avatar_color,
                      COUNT(qa.id) AS quizzes_taken,
                      ROUND(COALESCE(AVG(qa.score_pct), 0), 1) AS avg_score
               FROM users u
               LEFT JOIN quiz_attempts qa ON qa.user_id = u.id
               WHERE u.role = 'student'
               GROUP BY u.id
               ORDER BY u.xp_points DESC, avg_score DESC
               LIMIT 15"""
        ).fetchall()
        return 200, {"leaderboard": [dict(r) for r in rows]}


# ======================== SUBJECTS & MATERIALS ========================

def _list_subjects(user_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        rows = conn.execute(
            """SELECT s.*,
                      (SELECT COUNT(*) FROM materials m WHERE m.subject_id = s.id) AS material_count,
                      (SELECT COUNT(*) FROM quizzes q WHERE q.subject_id = s.id) AS quiz_count,
                      (SELECT COUNT(*) FROM material_progress mp
                       JOIN materials m2 ON m2.id = mp.material_id
                       WHERE m2.subject_id = s.id AND mp.user_id = ? AND mp.completed = 1) AS completed_count
               FROM subjects s
               ORDER BY s.id ASC""",
            (user_id,),
        ).fetchall()
        return 200, {"subjects": [dict(r) for r in rows]}


def _list_materials(user_id: int, query: dict) -> tuple[int, dict]:
    sql = """SELECT m.id, m.subject_id, m.title, m.summary, m.difficulty, m.est_minutes,
                    m.resource_url, m.order_index, m.created_at,
                    s.name AS subject_name, s.color AS subject_color, s.icon AS subject_icon,
                    COALESCE(mp.completed, 0) AS completed,
                    COALESCE(mp.bookmarked, 0) AS bookmarked
             FROM materials m
             JOIN subjects s ON s.id = m.subject_id
             LEFT JOIN material_progress mp ON mp.material_id = m.id AND mp.user_id = ?
             WHERE 1=1"""
    params = [user_id]
    if query.get("subject_id") and query["subject_id"].isdigit():
        sql += " AND m.subject_id = ?"
        params.append(int(query["subject_id"]))
    if query.get("difficulty"):
        sql += " AND m.difficulty = ?"
        params.append(query["difficulty"])
    if query.get("bookmarked") == "1":
        sql += " AND COALESCE(mp.bookmarked, 0) = 1"
    if query.get("search"):
        q = f"%{query['search'].strip()}%"
        sql += " AND (m.title LIKE ? OR m.summary LIKE ? OR s.name LIKE ?)"
        params.extend([q, q, q])
    sql += " ORDER BY m.subject_id ASC, m.order_index ASC, m.id ASC"
    with get_db() as conn:
        rows = conn.execute(sql, params).fetchall()
        return 200, {"materials": [dict(r) for r in rows]}


def _get_material(user_id: int, material_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        row = conn.execute(
            """SELECT m.*, s.name AS subject_name, s.color AS subject_color, s.icon AS subject_icon,
                      COALESCE(mp.completed, 0) AS completed,
                      COALESCE(mp.bookmarked, 0) AS bookmarked
               FROM materials m
               JOIN subjects s ON s.id = m.subject_id
               LEFT JOIN material_progress mp ON mp.material_id = m.id AND mp.user_id = ?
               WHERE m.id = ?""",
            (user_id, material_id),
        ).fetchone()
        if not row:
            raise APIError(404, "Learning material not found.")
        data = dict(row)
        try:
            data["key_takeaways"] = json.loads(data["key_takeaways"] or "[]")
        except Exception:
            data["key_takeaways"] = []
        # Next/prev in same subject
        siblings = conn.execute(
            "SELECT id, title FROM materials WHERE subject_id = ? ORDER BY order_index, id",
            (row["subject_id"],),
        ).fetchall()
        related_quizzes = conn.execute(
            "SELECT id, title, difficulty, time_limit_mins FROM quizzes WHERE subject_id = ?",
            (row["subject_id"],),
        ).fetchall()
        return 200, {
            "material": data,
            "siblings": [dict(s) for s in siblings],
            "related_quizzes": [dict(q) for q in related_quizzes],
        }


def _toggle_material_flag(user_id: int, material_id: int, flag: str) -> tuple[int, dict]:
    with get_db() as conn:
        mat = conn.execute("SELECT id, title FROM materials WHERE id = ?", (material_id,)).fetchone()
        if not mat:
            raise APIError(404, "Learning material not found.")
        cur = conn.execute(
            "SELECT completed, bookmarked FROM material_progress WHERE user_id = ? AND material_id = ?",
            (user_id, material_id),
        ).fetchone()
        if cur:
            new_val = 0 if cur[flag] else 1
            completed_at = utc_now_iso() if (flag == "completed" and new_val == 1) else None
            if flag == "completed":
                conn.execute(
                    "UPDATE material_progress SET completed = ?, completed_at = ? WHERE user_id = ? AND material_id = ?",
                    (new_val, completed_at, user_id, material_id),
                )
            else:
                conn.execute(
                    "UPDATE material_progress SET bookmarked = ? WHERE user_id = ? AND material_id = ?",
                    (new_val, user_id, material_id),
                )
        else:
            new_val = 1
            conn.execute(
                """INSERT INTO material_progress (user_id, material_id, completed, bookmarked, completed_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    user_id,
                    material_id,
                    1 if flag == "completed" else 0,
                    1 if flag == "bookmarked" else 0,
                    utc_now_iso() if flag == "completed" else None,
                ),
            )
        xp_delta = 0
        if flag == "completed" and new_val == 1:
            xp_delta = 30
            log_activity(conn, user_id, "material", f"Completed lesson: {mat['title']}", xp_delta)
        user_xp = conn.execute("SELECT xp_points FROM users WHERE id = ?", (user_id,)).fetchone()["xp_points"]
        return 200, {flag: bool(new_val), "xp_awarded": xp_delta, "xp_points": user_xp}


# ======================== QUIZZES ========================

def _list_quizzes(user_id: int, query: dict) -> tuple[int, dict]:
    sql = """SELECT q.*, s.name AS subject_name, s.color AS subject_color, s.icon AS subject_icon,
                    (SELECT COUNT(*) FROM questions WHERE quiz_id = q.id) AS question_count,
                    (SELECT COUNT(*) FROM quiz_attempts WHERE quiz_id = q.id AND user_id = ?) AS attempt_count,
                    (SELECT ROUND(MAX(score_pct), 1) FROM quiz_attempts WHERE quiz_id = q.id AND user_id = ?) AS best_score
             FROM quizzes q
             JOIN subjects s ON s.id = q.subject_id
             WHERE 1=1"""
    params = [user_id, user_id]
    if query.get("subject_id") and query["subject_id"].isdigit():
        sql += " AND q.subject_id = ?"
        params.append(int(query["subject_id"]))
    if query.get("difficulty"):
        sql += " AND q.difficulty = ?"
        params.append(query["difficulty"])
    sql += " ORDER BY q.subject_id ASC, q.id ASC"
    with get_db() as conn:
        rows = conn.execute(sql, params).fetchall()
        return 200, {"quizzes": [dict(r) for r in rows]}


def _get_quiz(quiz_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        quiz = conn.execute(
            """SELECT q.*, s.name AS subject_name, s.color AS subject_color
               FROM quizzes q JOIN subjects s ON s.id = q.subject_id
               WHERE q.id = ?""",
            (quiz_id,),
        ).fetchone()
        if not quiz:
            raise APIError(404, "Quiz not found.")
        questions = conn.execute(
            """SELECT id, prompt, options_json, topic_tag, difficulty, points
               FROM questions WHERE quiz_id = ? ORDER BY id ASC""",
            (quiz_id,),
        ).fetchall()
        q_list = []
        for q in questions:
            q_list.append({
                "id": q["id"],
                "prompt": q["prompt"],
                "options": json.loads(q["options_json"] or "[]"),
                "topic_tag": q["topic_tag"],
                "difficulty": q["difficulty"],
                "points": q["points"],
            })
        return 200, {"quiz": dict(quiz), "questions": q_list}


def _submit_quiz(user_id: int, quiz_id: int, body: dict) -> tuple[int, dict]:
    submitted = body.get("answers") or {}
    if not isinstance(submitted, dict):
        raise APIError(400, "Answers must be a JSON object mapping question_id to option index.")
    time_taken = max(0, int(body.get("time_taken_secs") or 0))

    with get_db() as conn:
        quiz = conn.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
        if not quiz:
            raise APIError(404, "Quiz not found.")
        questions = conn.execute(
            "SELECT * FROM questions WHERE quiz_id = ? ORDER BY id ASC", (quiz_id,)
        ).fetchall()
        if not questions:
            raise APIError(400, "This quiz has no questions yet.")

        correct_count = 0
        results = []
        for q in questions:
            qid_str = str(q["id"])
            sel = submitted.get(qid_str)
            try:
                sel_idx = int(sel) if sel is not None else -1
            except (TypeError, ValueError):
                sel_idx = -1
            is_correct = sel_idx == q["correct_index"]
            if is_correct:
                correct_count += 1
            results.append({
                "question_id": q["id"],
                "prompt": q["prompt"],
                "options": json.loads(q["options_json"] or "[]"),
                "selected_index": sel_idx,
                "correct_index": q["correct_index"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
                "topic_tag": q["topic_tag"],
            })

        total = len(questions)
        score_pct = round((correct_count / total) * 100, 1)
        passed = 1 if score_pct >= quiz["passing_score"] else 0
        xp_earned = correct_count * 25 + (50 if passed else 10)
        cur = conn.execute(
            """INSERT INTO quiz_attempts
               (user_id, quiz_id, score_pct, correct_count, total_questions, xp_earned,
                time_taken_secs, passed, answers_json, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id, quiz_id, score_pct, correct_count, total, xp_earned,
                time_taken, passed, json.dumps(results), utc_now_iso(),
            ),
        )
        attempt_id = cur.lastrowid
        log_activity(conn, user_id, "quiz", f"Scored {round(score_pct)}% on {quiz['title']}", xp_earned)
        new_xp = conn.execute("SELECT xp_points FROM users WHERE id = ?", (user_id,)).fetchone()["xp_points"]

        return 201, {
            "attempt": {
                "id": attempt_id,
                "quiz_id": quiz_id,
                "quiz_title": quiz["title"],
                "score_pct": score_pct,
                "correct_count": correct_count,
                "total_questions": total,
                "passing_score": quiz["passing_score"],
                "passed": bool(passed),
                "xp_earned": xp_earned,
                "time_taken_secs": time_taken,
                "results": results,
            },
            "xp_points": new_xp,
        }


def _list_attempts(user_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        rows = conn.execute(
            """SELECT qa.id, qa.quiz_id, qa.score_pct, qa.correct_count, qa.total_questions,
                      qa.xp_earned, qa.time_taken_secs, qa.passed, qa.created_at,
                      q.title AS quiz_title, q.difficulty, q.passing_score,
                      s.name AS subject_name, s.color AS subject_color
               FROM quiz_attempts qa
               JOIN quizzes q ON q.id = qa.quiz_id
               JOIN subjects s ON s.id = q.subject_id
               WHERE qa.user_id = ?
               ORDER BY qa.created_at DESC""",
            (user_id,),
        ).fetchall()
        return 200, {"attempts": [dict(r) for r in rows]}


def _get_attempt(user: dict, attempt_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        row = conn.execute(
            """SELECT qa.*, q.title AS quiz_title, q.passing_score, s.name AS subject_name, s.color AS subject_color
               FROM quiz_attempts qa
               JOIN quizzes q ON q.id = qa.quiz_id
               JOIN subjects s ON s.id = q.subject_id
               WHERE qa.id = ?""",
            (attempt_id,),
        ).fetchone()
        if not row:
            raise APIError(404, "Attempt not found.")
        if row["user_id"] != user["id"] and user["role"] != "admin":
            raise APIError(403, "Not authorized to view this attempt.")
        data = dict(row)
        data["results"] = json.loads(data.pop("answers_json") or "[]")
        data["passed"] = bool(data["passed"])
        return 200, {"attempt": data}


# ======================== AI DOUBT SOLVER ========================

def _list_doubt_sessions(user_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        rows = conn.execute(
            """SELECT ds.*, s.name AS subject_name, s.color AS subject_color,
                      (SELECT COUNT(*) FROM doubt_messages WHERE session_id = ds.id) AS message_count
               FROM doubt_sessions ds
               LEFT JOIN subjects s ON s.id = ds.subject_id
               WHERE ds.user_id = ?
               ORDER BY ds.updated_at DESC""",
            (user_id,),
        ).fetchall()
        return 200, {"sessions": [dict(r) for r in rows]}


def _create_doubt_session(user_id: int, body: dict) -> tuple[int, dict]:
    title = (body.get("title") or "New Study Session").strip()[:100]
    subject_id = body.get("subject_id")
    if subject_id in ("", None):
        subject_id = None
    else:
        subject_id = int(subject_id)
    now = utc_now_iso()
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO doubt_sessions (user_id, subject_id, title, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, subject_id, title, now, now),
        )
        row = conn.execute("SELECT * FROM doubt_sessions WHERE id = ?", (cur.lastrowid,)).fetchone()
        return 201, {"session": dict(row)}


def _get_doubt_session(user_id: int, session_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        sess = conn.execute(
            """SELECT ds.*, s.name AS subject_name, s.color AS subject_color
               FROM doubt_sessions ds
               LEFT JOIN subjects s ON s.id = ds.subject_id
               WHERE ds.id = ? AND ds.user_id = ?""",
            (session_id, user_id),
        ).fetchone()
        if not sess:
            raise APIError(404, "Doubt session not found.")
        msgs = conn.execute(
            "SELECT * FROM doubt_messages WHERE session_id = ? ORDER BY id ASC", (session_id,)
        ).fetchall()
        out_msgs = []
        for m in msgs:
            d = dict(m)
            try:
                d["followups"] = json.loads(d.pop("followups_json") or "[]")
            except Exception:
                d["followups"] = []
            out_msgs.append(d)
        return 200, {"session": dict(sess), "messages": out_msgs}


def _delete_doubt_session(user_id: int, session_id: int) -> tuple[int, dict]:
    with get_db() as conn:
        res = conn.execute(
            "DELETE FROM doubt_sessions WHERE id = ? AND user_id = ?", (session_id, user_id)
        )
        if res.rowcount == 0:
            raise APIError(404, "Doubt session not found.")
        return 200, {"deleted": True}


def _ask_doubt(user_id: int, body: dict) -> tuple[int, dict]:
    question = (body.get("question") or "").strip()
    if len(question) < 2:
        raise APIError(400, "Please type your question before sending.")
    if len(question) > 2000:
        raise APIError(400, "Question is too long (max 2000 characters).")
    session_id = body.get("session_id")
    subject_id = body.get("subject_id")
    if subject_id in ("", None):
        subject_id = None
    else:
        subject_id = int(subject_id)

    now = utc_now_iso()
    with get_db() as conn:
        if session_id:
            sess = conn.execute(
                "SELECT * FROM doubt_sessions WHERE id = ? AND user_id = ?",
                (int(session_id), user_id),
            ).fetchone()
            if not sess:
                raise APIError(404, "Doubt session not found.")
            sid = sess["id"]
            if subject_id is None:
                subject_id = sess["subject_id"]
        else:
            title = (question[:54] + "...") if len(question) > 57 else question
            cur = conn.execute(
                """INSERT INTO doubt_sessions (user_id, subject_id, title, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, subject_id, title, now, now),
            )
            sid = cur.lastrowid

        history_rows = conn.execute(
            "SELECT sender, content FROM doubt_messages WHERE session_id = ? ORDER BY id DESC LIMIT 6",
            (sid,),
        ).fetchall()
        history = list(reversed([dict(r) for r in history_rows]))

        # Save student message
        uc = conn.execute(
            """INSERT INTO doubt_messages (session_id, sender, content, topic_tag, engine_source, followups_json, created_at)
               VALUES (?, 'student', ?, '', '', '[]', ?)""",
            (sid, question, now),
        )
        # Generate AI reply
        ai_res = solve_doubt(conn, question, subject_id=subject_id, history=history)
        ac = conn.execute(
            """INSERT INTO doubt_messages (session_id, sender, content, topic_tag, engine_source, followups_json, created_at)
               VALUES (?, 'ai', ?, ?, ?, ?, ?)""",
            (
                sid,
                ai_res["answer"],
                ai_res.get("topic_tag", ""),
                ai_res.get("engine_source", "studyai-local-tutor"),
                json.dumps(ai_res.get("followups", [])),
                utc_now_iso(),
            ),
        )
        conn.execute("UPDATE doubt_sessions SET updated_at = ? WHERE id = ?", (utc_now_iso(), sid))
        log_activity(conn, user_id, "doubt", f"Asked AI Tutor: {question[:60]}", 15)

        student_msg = dict(conn.execute("SELECT * FROM doubt_messages WHERE id = ?", (uc.lastrowid,)).fetchone())
        student_msg["followups"] = []
        ai_msg = dict(conn.execute("SELECT * FROM doubt_messages WHERE id = ?", (ac.lastrowid,)).fetchone())
        ai_msg["followups"] = json.loads(ai_msg.pop("followups_json") or "[]")
        new_xp = conn.execute("SELECT xp_points FROM users WHERE id = ?", (user_id,)).fetchone()["xp_points"]

        return 201, {
            "session_id": sid,
            "student_message": student_msg,
            "ai_message": ai_msg,
            "xp_points": new_xp,
        }


def _doubt_feedback(user_id: int, message_id: int, body: dict) -> tuple[int, dict]:
    helpful = 1 if body.get("helpful") else 0
    with get_db() as conn:
        row = conn.execute(
            """SELECT dm.id FROM doubt_messages dm
               JOIN doubt_sessions ds ON ds.id = dm.session_id
               WHERE dm.id = ? AND ds.user_id = ? AND dm.sender = 'ai'""",
            (message_id, user_id),
        ).fetchone()
        if not row:
            raise APIError(404, "Message not found.")
        conn.execute("UPDATE doubt_messages SET helpful = ? WHERE id = ?", (helpful, message_id))
        return 200, {"message_id": message_id, "helpful": bool(helpful)}


# ======================== ADMIN ========================

def _handle_admin(method: str, sub: list, body: dict, admin: dict) -> tuple[int, dict]:
    # Overview KPIs
    if method == "GET" and sub == ["overview"]:
        with get_db() as conn:
            total_students = conn.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0]
            total_admins = conn.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0]
            total_subjects = conn.execute("SELECT COUNT(*) FROM subjects").fetchone()[0]
            total_materials = conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0]
            total_quizzes = conn.execute("SELECT COUNT(*) FROM quizzes").fetchone()[0]
            total_questions = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
            att = conn.execute(
                "SELECT COUNT(*) AS cnt, ROUND(COALESCE(AVG(score_pct), 0), 1) AS avg_s, SUM(CASE WHEN passed=1 THEN 1 ELSE 0 END) AS pass_c FROM quiz_attempts"
            ).fetchone()
            total_doubts = conn.execute("SELECT COUNT(*) FROM doubt_messages WHERE sender='student'").fetchone()[0]
            helpful_stats = conn.execute(
                "SELECT SUM(CASE WHEN helpful=1 THEN 1 ELSE 0 END) AS up, COUNT(helpful) AS total FROM doubt_messages WHERE sender='ai'"
            ).fetchone()
            subject_perf = conn.execute(
                """SELECT s.id, s.name, s.color,
                          COUNT(qa.id) AS attempts,
                          ROUND(COALESCE(AVG(qa.score_pct), 0), 1) AS avg_score,
                          (SELECT COUNT(*) FROM materials WHERE subject_id = s.id) AS materials,
                          (SELECT COUNT(*) FROM quizzes WHERE subject_id = s.id) AS quizzes
                   FROM subjects s
                   LEFT JOIN quizzes q ON q.subject_id = s.id
                   LEFT JOIN quiz_attempts qa ON qa.quiz_id = q.id
                   GROUP BY s.id
                   ORDER BY s.id ASC"""
            ).fetchall()
            recent_attempts = conn.execute(
                """SELECT qa.id, qa.score_pct, qa.passed, qa.created_at, u.name AS student_name,
                          u.email AS student_email, q.title AS quiz_title, s.name AS subject_name
                   FROM quiz_attempts qa
                   JOIN users u ON u.id = qa.user_id
                   JOIN quizzes q ON q.id = qa.quiz_id
                   JOIN subjects s ON s.id = q.subject_id
                   ORDER BY qa.created_at DESC LIMIT 10"""
            ).fetchall()
            return 200, {
                "kpis": {
                    "students": total_students,
                    "admins": total_admins,
                    "subjects": total_subjects,
                    "materials": total_materials,
                    "quizzes": total_quizzes,
                    "questions": total_questions,
                    "attempts": att["cnt"] or 0,
                    "avg_score": att["avg_s"] or 0,
                    "pass_rate": round(((att["pass_c"] or 0) / att["cnt"]) * 100, 1) if att["cnt"] else 0,
                    "doubts_asked": total_doubts,
                    "ai_helpful_rate": round(((helpful_stats["up"] or 0) / helpful_stats["total"]) * 100, 1) if helpful_stats["total"] else 100,
                },
                "subject_performance": [dict(r) for r in subject_perf],
                "recent_attempts": [dict(r) for r in recent_attempts],
            }

    # Users management
    if method == "GET" and sub == ["users"]:
        with get_db() as conn:
            rows = conn.execute(
                """SELECT u.id, u.name, u.email, u.role, u.grade_level, u.streak_days,
                          u.xp_points, u.avatar_color, u.created_at,
                          (SELECT COUNT(*) FROM quiz_attempts WHERE user_id = u.id) AS attempts_count,
                          (SELECT ROUND(COALESCE(AVG(score_pct), 0), 1) FROM quiz_attempts WHERE user_id = u.id) AS avg_score,
                          (SELECT COUNT(*) FROM material_progress WHERE user_id = u.id AND completed = 1) AS lessons_done
                   FROM users u ORDER BY u.id ASC"""
            ).fetchall()
            return 200, {"users": [dict(r) for r in rows]}
    if method == "PUT" and len(sub) == 3 and sub[0] == "users" and sub[1].isdigit() and sub[2] == "role":
        target_id = int(sub[1])
        new_role = body.get("role")
        if new_role not in ("student", "admin"):
            raise APIError(400, "Role must be 'student' or 'admin'.")
        if target_id == admin["id"] and new_role != "admin":
            raise APIError(400, "You cannot remove your own admin privileges.")
        with get_db() as conn:
            conn.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, target_id))
            return 200, {"updated": True, "role": new_role}
    if method == "DELETE" and len(sub) == 2 and sub[0] == "users" and sub[1].isdigit():
        target_id = int(sub[1])
        if target_id == admin["id"]:
            raise APIError(400, "You cannot delete your own account.")
        with get_db() as conn:
            res = conn.execute("DELETE FROM users WHERE id = ?", (target_id,))
            if res.rowcount == 0:
                raise APIError(404, "User not found.")
            return 200, {"deleted": True}

    # Subjects CRUD
    if method == "POST" and sub == ["subjects"]:
        name = (body.get("name") or "").strip()
        desc = (body.get("description") or "").strip()
        if not name or not desc:
            raise APIError(400, "Subject name and description are required.")
        color = body.get("color") or "#6366f1"
        icon = body.get("icon") or "book"
        difficulty = body.get("difficulty") or "Intermediate"
        slug = _slugify(name)
        with get_db() as conn:
            if conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone():
                slug = f"{slug}-{int(conn.execute('SELECT COUNT(*) FROM subjects').fetchone()[0]) + 1}"
            cur = conn.execute(
                """INSERT INTO subjects (name, slug, description, icon, color, difficulty, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (name, slug, desc, icon, color, difficulty, utc_now_iso()),
            )
            row = conn.execute("SELECT * FROM subjects WHERE id = ?", (cur.lastrowid,)).fetchone()
            return 201, {"subject": dict(row)}
    if method == "PUT" and len(sub) == 2 and sub[0] == "subjects" and sub[1].isdigit():
        sid = int(sub[1])
        with get_db() as conn:
            row = conn.execute("SELECT * FROM subjects WHERE id = ?", (sid,)).fetchone()
            if not row:
                raise APIError(404, "Subject not found.")
            conn.execute(
                "UPDATE subjects SET name=?, description=?, color=?, difficulty=?, icon=? WHERE id=?",
                (
                    (body.get("name") or row["name"]).strip(),
                    (body.get("description") or row["description"]).strip(),
                    body.get("color") or row["color"],
                    body.get("difficulty") or row["difficulty"],
                    body.get("icon") or row["icon"],
                    sid,
                ),
            )
            return 200, {"subject": dict(conn.execute("SELECT * FROM subjects WHERE id = ?", (sid,)).fetchone())}
    if method == "DELETE" and len(sub) == 2 and sub[0] == "subjects" and sub[1].isdigit():
        with get_db() as conn:
            res = conn.execute("DELETE FROM subjects WHERE id = ?", (int(sub[1]),))
            if res.rowcount == 0:
                raise APIError(404, "Subject not found.")
            return 200, {"deleted": True}

    # Materials CRUD
    if method == "POST" and sub == ["materials"]:
        title = (body.get("title") or "").strip()
        summary = (body.get("summary") or "").strip()
        content = (body.get("content_markdown") or "").strip()
        if not title or not body.get("subject_id") or not content:
            raise APIError(400, "Subject, title, and lesson content are required.")
        takeaways = body.get("key_takeaways") or []
        if isinstance(takeaways, str):
            takeaways = [t.strip() for t in takeaways.splitlines() if t.strip()]
        with get_db() as conn:
            sid = int(body["subject_id"])
            if not conn.execute("SELECT id FROM subjects WHERE id = ?", (sid,)).fetchone():
                raise APIError(404, "Subject not found.")
            order_idx = conn.execute("SELECT COALESCE(MAX(order_index), 0) + 1 FROM materials WHERE subject_id = ?", (sid,)).fetchone()[0]
            cur = conn.execute(
                """INSERT INTO materials
                   (subject_id, title, summary, content_markdown, key_takeaways, difficulty, est_minutes, resource_url, order_index, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    sid, title, summary or title, content, json.dumps(takeaways),
                    body.get("difficulty") or "Beginner",
                    max(3, int(body.get("est_minutes") or 15)),
                    (body.get("resource_url") or "").strip(),
                    order_idx, utc_now_iso(),
                ),
            )
            return 201, {"material": dict(conn.execute("SELECT * FROM materials WHERE id = ?", (cur.lastrowid,)).fetchone())}
    if method == "DELETE" and len(sub) == 2 and sub[0] == "materials" and sub[1].isdigit():
        with get_db() as conn:
            res = conn.execute("DELETE FROM materials WHERE id = ?", (int(sub[1]),))
            if res.rowcount == 0:
                raise APIError(404, "Material not found.")
            return 200, {"deleted": True}

    # Quizzes & Questions CRUD
    if method == "POST" and sub == ["quizzes"]:
        title = (body.get("title") or "").strip()
        if not title or not body.get("subject_id"):
            raise APIError(400, "Subject and quiz title are required.")
        with get_db() as conn:
            sid = int(body["subject_id"])
            if not conn.execute("SELECT id FROM subjects WHERE id = ?", (sid,)).fetchone():
                raise APIError(404, "Subject not found.")
            cur = conn.execute(
                """INSERT INTO quizzes (subject_id, title, description, difficulty, time_limit_mins, passing_score, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    sid,
                    title,
                    (body.get("description") or "Practice assessment").strip(),
                    body.get("difficulty") or "Beginner",
                    max(1, int(body.get("time_limit_mins") or 10)),
                    max(10, min(100, int(body.get("passing_score") or 70))),
                    utc_now_iso(),
                ),
            )
            qid = cur.lastrowid
            # Optionally create initial questions if included
            for item in (body.get("questions") or []):
                opts = item.get("options") or []
                if item.get("prompt") and len(opts) >= 2:
                    conn.execute(
                        """INSERT INTO questions (quiz_id, prompt, options_json, correct_index, explanation, topic_tag, difficulty, points)
                           VALUES (?, ?, ?, ?, ?, ?, ?, 10)""",
                        (
                            qid, item["prompt"].strip(), json.dumps(opts),
                            int(item.get("correct_index", 0)),
                            (item.get("explanation") or "").strip(),
                            (item.get("topic_tag") or "General").strip(),
                            item.get("difficulty") or "Beginner",
                        ),
                    )
            return 201, {"quiz": dict(conn.execute("SELECT * FROM quizzes WHERE id = ?", (qid,)).fetchone())}
    if method == "DELETE" and len(sub) == 2 and sub[0] == "quizzes" and sub[1].isdigit():
        with get_db() as conn:
            res = conn.execute("DELETE FROM quizzes WHERE id = ?", (int(sub[1]),))
            if res.rowcount == 0:
                raise APIError(404, "Quiz not found.")
            return 200, {"deleted": True}
    if method == "POST" and len(sub) == 3 and sub[0] == "quizzes" and sub[1].isdigit() and sub[2] == "questions":
        qid = int(sub[1])
        prompt = (body.get("prompt") or "").strip()
        options = body.get("options") or []
        if not prompt or len(options) < 2:
            raise APIError(400, "Question prompt and at least 2 options are required.")
        correct_idx = int(body.get("correct_index", 0))
        if not (0 <= correct_idx < len(options)):
            raise APIError(400, "Correct option index is out of range.")
        with get_db() as conn:
            if not conn.execute("SELECT id FROM quizzes WHERE id = ?", (qid,)).fetchone():
                raise APIError(404, "Quiz not found.")
            cur = conn.execute(
                """INSERT INTO questions (quiz_id, prompt, options_json, correct_index, explanation, topic_tag, difficulty, points)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 10)""",
                (
                    qid, prompt, json.dumps([str(o).strip() for o in options]),
                    correct_idx,
                    (body.get("explanation") or "").strip(),
                    (body.get("topic_tag") or "General").strip(),
                    body.get("difficulty") or "Beginner",
                ),
            )
            return 201, {"question": dict(conn.execute("SELECT * FROM questions WHERE id = ?", (cur.lastrowid,)).fetchone())}
    if method == "DELETE" and len(sub) == 2 and sub[0] == "questions" and sub[1].isdigit():
        with get_db() as conn:
            res = conn.execute("DELETE FROM questions WHERE id = ?", (int(sub[1]),))
            if res.rowcount == 0:
                raise APIError(404, "Question not found.")
            return 200, {"deleted": True}

    # Attempts & Doubts logs
    if method == "GET" and sub == ["attempts"]:
        with get_db() as conn:
            rows = conn.execute(
                """SELECT qa.id, qa.score_pct, qa.correct_count, qa.total_questions, qa.passed,
                          qa.time_taken_secs, qa.created_at, u.name AS student_name, u.email AS student_email,
                          q.title AS quiz_title, s.name AS subject_name
                   FROM quiz_attempts qa
                   JOIN users u ON u.id = qa.user_id
                   JOIN quizzes q ON q.id = qa.quiz_id
                   JOIN subjects s ON s.id = q.subject_id
                   ORDER BY qa.created_at DESC LIMIT 100"""
            ).fetchall()
            return 200, {"attempts": [dict(r) for r in rows]}
    if method == "GET" and sub == ["doubts"]:
        with get_db() as conn:
            rows = conn.execute(
                """SELECT dm.id, dm.content, dm.created_at, u.name AS student_name,
                          ds.title AS session_title, s.name AS subject_name,
                          (SELECT dm2.engine_source FROM doubt_messages dm2
                           WHERE dm2.session_id = dm.session_id AND dm2.id > dm.id AND dm2.sender = 'ai'
                           ORDER BY dm2.id ASC LIMIT 1) AS engine_source,
                          (SELECT dm2.helpful FROM doubt_messages dm2
                           WHERE dm2.session_id = dm.session_id AND dm2.id > dm.id AND dm2.sender = 'ai'
                           ORDER BY dm2.id ASC LIMIT 1) AS helpful
                   FROM doubt_messages dm
                   JOIN doubt_sessions ds ON ds.id = dm.session_id
                   JOIN users u ON u.id = ds.user_id
                   LEFT JOIN subjects s ON s.id = ds.subject_id
                   WHERE dm.sender = 'student'
                   ORDER BY dm.created_at DESC LIMIT 50"""
            ).fetchall()
            return 200, {"doubts": [dict(r) for r in rows]}

    raise APIError(404, "Admin endpoint not found.")
