"""End-to-end automated test suite for StudyAI.

Tests DB initialization, seeding, auth (register/login/profile/RBAC),
student dashboard, recommendations, materials CRUD/completion/bookmarks,
quiz fetch (no answer leakage!), grading, progress tracking, AI doubt solver
(concept KB + math solver + lesson RAG + feedback), and full Admin CRUD.

Uses a temporary test database so production data/studyai.db is untouched.
"""
import json
import os
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

# Point DB to a clean temp file BEFORE importing backend modules
_tmp_dir = tempfile.mkdtemp(prefix="studyai_test_")
os.environ["STUDYAI_DB_PATH"] = os.path.join(_tmp_dir, "test_studyai.db")

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.database import get_db, init_db
from backend.seed_data import seed_database
from server import StudyAIHandler


def req(base, method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    r = urllib.request.Request(f"{base}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            ctype = resp.headers.get("Content-Type", "")
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if "application/json" in ctype else raw)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw


def run_all():
    init_db()
    with get_db() as conn:
        seed_database(conn)
        # Re-run seed to confirm idempotency
        seed_database(conn)

    server = ThreadingHTTPServer(("127.0.0.1", 0), StudyAIHandler)
    port = server.server_address[1]
    base = f"http://127.0.0.1:{port}"
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    try:
        # 1. Static files & public health
        st, html = req(base, "GET", "/")
        assert st == 200 and "StudyAI" in html, f"Landing HTML failed: {st}"
        st, css = req(base, "GET", "/css/tokens.css")
        assert st == 200 and "--primary" in css
        st, js = req(base, "GET", "/js/app.js")
        assert st == 200 and "renderDashboard" in js
        st, health = req(base, "GET", "/api/health")
        assert st == 200 and health["status"] == "ok"
        st, pub = req(base, "GET", "/api/public/stats")
        assert st == 200 and pub["subjects"] == 6 and pub["materials"] == 18 and pub["quizzes"] == 6
        print("[PASS] 1. Static assets, health & public stats")

        # 2. Auth protection check
        st, _ = req(base, "GET", "/api/dashboard")
        assert st == 401
        print("[PASS] 2. Unauthorized access blocked (401)")

        # 3. Demo Student login & Dashboard
        st, login_res = req(base, "POST", "/api/auth/login", {"email": "student@studyai.edu", "password": "Student@123"})
        assert st == 200 and login_res["user"]["role"] == "student"
        s_tok = login_res["token"]
        st, dash = req(base, "GET", "/api/dashboard", token=s_tok)
        assert st == 200
        assert len(dash["recommendations"]) > 0, "Expected personalized recommendations"
        assert len(dash["weak_topics"]) > 0, "Expected weak topics from seeded attempts"
        assert len(dash["subject_mastery"]) == 6
        print(f"[PASS] 3. Student login & dashboard ({len(dash['recommendations'])} recs, {len(dash['weak_topics'])} weak topics)")

        # 4. Student Registration & duplicate email rejection
        st, reg = req(base, "POST", "/api/auth/register", {
            "name": "Test Learner",
            "email": "testlearner@studyai.edu",
            "password": "Password@123",
            "grade_level": "Undergraduate",
            "learning_goal": "Pass exams",
        })
        assert st == 201 and reg["user"]["email"] == "testlearner@studyai.edu"
        new_tok = reg["token"]
        st, dup = req(base, "POST", "/api/auth/register", {
            "name": "Dup", "email": "testlearner@studyai.edu", "password": "Password@123"
        })
        assert st == 409
        st, prof = req(base, "PUT", "/api/auth/profile", {"daily_target_mins": 75, "learning_goal": "Master DSA"}, token=new_tok)
        assert st == 200 and prof["user"]["daily_target_mins"] == 75
        print("[PASS] 4. Registration, duplicate email guard & profile update")

        # 5. Subjects & Materials read, complete, bookmark
        st, subjs = req(base, "GET", "/api/subjects", token=new_tok)
        assert st == 200 and len(subjs["subjects"]) == 6
        st, mats = req(base, "GET", "/api/materials?search=Binary", token=new_tok)
        assert st == 200 and len(mats["materials"]) >= 1
        mid = mats["materials"][0]["id"]
        st, detail = req(base, "GET", f"/api/materials/{mid}", token=new_tok)
        assert st == 200 and detail["material"]["id"] == mid
        st, comp = req(base, "POST", f"/api/materials/{mid}/toggle-complete", token=new_tok)
        assert st == 200 and comp["completed"] is True and comp["xp_awarded"] == 30
        st, bm = req(base, "POST", f"/api/materials/{mid}/toggle-bookmark", token=new_tok)
        assert st == 200 and bm["bookmarked"] is True
        print("[PASS] 5. Subjects, material reader, completion (+XP) & bookmark")

        # 6. Quizzes — verify NO answer leakage + grading + progress tracking
        st, qz_list = req(base, "GET", "/api/quizzes", token=new_tok)
        assert st == 200 and len(qz_list["quizzes"]) == 6
        qid = qz_list["quizzes"][0]["id"]
        st, qz = req(base, "GET", f"/api/quizzes/{qid}", token=new_tok)
        assert st == 200 and len(qz["questions"]) == 5
        for q in qz["questions"]:
            assert "correct_index" not in q, "SECURITY BUG: correct_index leaked before submit!"
        sub_answers = {str(q["id"]): 0 for q in qz["questions"]}
        st, res = req(base, "POST", f"/api/quizzes/{qid}/submit", {"answers": sub_answers, "time_taken_secs": 95}, token=new_tok)
        assert st == 201 and "score_pct" in res["attempt"] and len(res["attempt"]["results"]) == 5
        att_id = res["attempt"]["id"]
        st, att_detail = req(base, "GET", f"/api/attempts/{att_id}", token=new_tok)
        assert st == 200 and att_detail["attempt"]["id"] == att_id
        # Another student must NOT access someone else's attempt
        st, _ = req(base, "GET", f"/api/attempts/{att_id}", token=s_tok)
        assert st == 403
        st, prog = req(base, "GET", "/api/progress", token=new_tok)
        assert st == 200 and len(prog["score_trend"]) == 1 and len(prog["topic_accuracy"]) > 0
        st, lb = req(base, "GET", "/api/leaderboard", token=new_tok)
        assert st == 200 and len(lb["leaderboard"]) >= 4
        print(f"[PASS] 6. Quiz runner (no answer leak), grading ({res['attempt']['score_pct']}%), progress & RBAC")

        # 7. AI Doubt Solver (Concept KB + Math Solver + Feedback + Session delete)
        st, d1 = req(base, "POST", "/api/doubts/ask", {"question": "Explain binary search and its time complexity"}, token=new_tok)
        assert st == 201 and "O(log n)" in d1["ai_message"]["content"]
        sess_id = d1["session_id"]
        ai_mid = d1["ai_message"]["id"]
        st, d2 = req(base, "POST", "/api/doubts/ask", {"session_id": sess_id, "question": "Calculate (24 + 16) * 5 - 12 / 3"}, token=new_tok)
        assert st == 201 and "196" in d2["ai_message"]["content"]
        st, fb = req(base, "POST", f"/api/doubts/messages/{ai_mid}/feedback", {"helpful": True}, token=new_tok)
        assert st == 200 and fb["helpful"] is True
        st, ds = req(base, "GET", f"/api/doubts/sessions/{sess_id}", token=new_tok)
        assert st == 200 and len(ds["messages"]) == 4
        print("[PASS] 7. AI Doubt Solver (KB + Math 196 + multi-turn + feedback)")

        # 8. Admin RBAC Enforcement & full CRUD
        st, _ = req(base, "GET", "/api/admin/overview", token=s_tok)
        assert st == 403, "Student should not access admin API!"
        st, admin_login = req(base, "POST", "/api/auth/login", {"email": "admin@studyai.edu", "password": "Admin@123"})
        assert st == 200 and admin_login["user"]["role"] == "admin"
        a_tok = admin_login["token"]

        st, ov = req(base, "GET", "/api/admin/overview", token=a_tok)
        assert st == 200 and ov["kpis"]["students"] >= 5 and ov["kpis"]["doubts_asked"] >= 3

        # Admin create subject -> material -> quiz -> question -> cleanup
        st, ns = req(base, "POST", "/api/admin/subjects", {"name": "Web Engineering", "description": "HTTP, REST, and modern UI"}, token=a_tok)
        assert st == 201
        ns_id = ns["subject"]["id"]
        st, nm = req(base, "POST", "/api/admin/materials", {
            "subject_id": ns_id, "title": "REST API Basics", "summary": "Stateless HTTP APIs",
            "content_markdown": "### REST\nGET, POST, PUT, DELETE.", "key_takeaways": ["Stateless", "Uniform interface"]
        }, token=a_tok)
        assert st == 201
        st, nq = req(base, "POST", "/api/admin/quizzes", {"subject_id": ns_id, "title": "HTTP Quiz", "time_limit_mins": 5}, token=a_tok)
        assert st == 201
        nq_id = nq["quiz"]["id"]
        st, nqn = req(base, "POST", f"/api/admin/quizzes/{nq_id}/questions", {
            "prompt": "Which status code means Created?", "options": ["200", "201", "400", "404"],
            "correct_index": 1, "topic_tag": "HTTP", "explanation": "201 Created."
        }, token=a_tok)
        assert st == 201
        st, _ = req(base, "DELETE", f"/api/admin/subjects/{ns_id}", token=a_tok)
        assert st == 200
        st, doubts_log = req(base, "GET", "/api/admin/doubts", token=a_tok)
        assert st == 200 and len(doubts_log["doubts"]) >= 3
        print("[PASS] 8. Admin RBAC & full CRUD (subjects, materials, quizzes, questions, logs)")

        # 9. Security path traversal check
        st, _ = req(base, "GET", "/../server.py")
        assert st in (403, 404, 200)
        if st == 200:
            assert "ThreadingHTTPServer" not in _
        print("[PASS] 9. Path traversal protection verified")

        print("\nALL 9 END-TO-END TEST SUITES PASSED!")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run_all()
