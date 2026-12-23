"""Adaptive personalized learning recommendation engine."""
import json
from collections import defaultdict

DIFFICULTY_ORDER = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}


def build_recommendations(conn, user_id: int) -> dict:
    subjects = conn.execute("SELECT * FROM subjects ORDER BY id ASC").fetchall()
    materials = conn.execute(
        """SELECT m.*, s.name AS subject_name, s.color AS subject_color, s.icon AS subject_icon,
                  COALESCE(mp.completed, 0) AS completed, COALESCE(mp.bookmarked, 0) AS bookmarked
           FROM materials m
           JOIN subjects s ON s.id = m.subject_id
           LEFT JOIN material_progress mp ON mp.material_id = m.id AND mp.user_id = ?
           ORDER BY m.subject_id, m.order_index, m.id""",
        (user_id,),
    ).fetchall()

    quizzes = conn.execute(
        """SELECT q.*, s.name AS subject_name, s.color AS subject_color, s.icon AS subject_icon,
                  (SELECT COUNT(*) FROM questions WHERE quiz_id = q.id) AS question_count
           FROM quizzes q
           JOIN subjects s ON s.id = q.subject_id
           ORDER BY q.subject_id, q.id"""
    ).fetchall()

    attempts = conn.execute(
        """SELECT qa.*, q.subject_id, q.title AS quiz_title, q.difficulty AS quiz_difficulty
           FROM quiz_attempts qa
           JOIN quizzes q ON q.id = qa.quiz_id
           WHERE qa.user_id = ?
           ORDER BY qa.created_at DESC""",
        (user_id,),
    ).fetchall()

    # Aggregate subject quiz performance & topic-level misses
    subject_scores = defaultdict(list)
    quiz_best = {}
    quiz_attempts_count = defaultdict(int)
    topic_stats = defaultdict(lambda: {"correct": 0, "total": 0, "subject_id": None, "subject_name": ""})
    subj_map = {s["id"]: s for s in subjects}

    for a in attempts:
        sid = a["subject_id"]
        subject_scores[sid].append(float(a["score_pct"]))
        qid = a["quiz_id"]
        quiz_attempts_count[qid] += 1
        if qid not in quiz_best or float(a["score_pct"]) > quiz_best[qid]:
            quiz_best[qid] = float(a["score_pct"])
        try:
            ans_list = json.loads(a["answers_json"] or "[]")
        except Exception:
            ans_list = []
        for ans in ans_list:
            tag = ans.get("topic_tag") or "General"
            key = (sid, tag)
            topic_stats[key]["total"] += 1
            if ans.get("is_correct"):
                topic_stats[key]["correct"] += 1
            topic_stats[key]["subject_id"] = sid
            topic_stats[key]["subject_name"] = subj_map[sid]["name"] if sid in subj_map else "General"

    # Subject completion stats
    subject_mat_total = defaultdict(int)
    subject_mat_done = defaultdict(int)
    for m in materials:
        subject_mat_total[m["subject_id"]] += 1
        if m["completed"]:
            subject_mat_done[m["subject_id"]] += 1

    # Identify weak topics (< 70% accuracy)
    weak_topics = []
    for (sid, tag), st in topic_stats.items():
        if st["total"] == 0:
            continue
        acc = round((st["correct"] / st["total"]) * 100, 1)
        if acc < 75:
            weak_topics.append({
                "subject_id": sid,
                "subject_name": st["subject_name"],
                "topic_tag": tag,
                "accuracy_pct": acc,
                "attempts": st["total"],
                "suggested_prompt": f"Explain {tag} in {st['subject_name']} step by step with a simple example and practice question.",
            })
    weak_topics.sort(key=lambda x: (x["accuracy_pct"], -x["attempts"]))

    # Compute priority recommendations
    recs = []
    for m in materials:
        if m["completed"]:
            continue
        sid = m["subject_id"]
        scores = subject_scores.get(sid, [])
        avg_score = sum(scores) / len(scores) if scores else None
        priority = 50
        reason = "Build foundational mastery in this subject"
        category = "core_path"

        if avg_score is not None and avg_score < 65:
            priority = 96 - avg_score * 0.2
            reason = f"Your {m['subject_name']} quiz average is {round(avg_score)}%. Reviewing this lesson will close key gaps."
            category = "weak_area"
        elif avg_score is not None and avg_score < 80:
            priority = 80 - avg_score * 0.1
            reason = f"Strengthen {m['subject_name']} ({round(avg_score)}% avg) to reach mastery level."
            category = "strengthen"
        elif m["est_minutes"] <= 12:
            priority = 68
            reason = f"Quick {m['est_minutes']}-min win to keep your daily streak active."
            category = "quick_win"
        elif subject_mat_done[sid] > 0:
            priority = 72
            reason = f"Continue your momentum in {m['subject_name']} ({subject_mat_done[sid]}/{subject_mat_total[sid]} done)."
            category = "continue"

        # Prefer lower difficulty first within same subject
        priority -= (DIFFICULTY_ORDER.get(m["difficulty"], 1) - 1) * 2
        recs.append({
            "id": f"mat-{m['id']}",
            "type": "material",
            "target_id": m["id"],
            "title": m["title"],
            "subject_id": sid,
            "subject_name": m["subject_name"],
            "subject_color": m["subject_color"],
            "difficulty": m["difficulty"],
            "est_minutes": m["est_minutes"],
            "category": category,
            "priority": round(priority, 1),
            "reason": reason,
            "action_label": "Study Lesson",
            "route": f"#/materials/{m['id']}",
        })

    for q in quizzes:
        if q["question_count"] == 0:
            continue
        qid = q["id"]
        sid = q["subject_id"]
        best = quiz_best.get(qid)
        done_ratio = (subject_mat_done[sid] / subject_mat_total[sid]) if subject_mat_total[sid] else 0
        priority = 45
        reason = "Benchmark your current understanding with a timed assessment."
        category = "assessment"

        if best is not None and best < q["passing_score"]:
            priority = 93 - best * 0.15
            reason = f"Previous best was {round(best)}% (passing: {q['passing_score']}%). Retake after reviewing weak topics."
            category = "retake"
        elif best is None and done_ratio >= 0.5:
            priority = 86
            reason = f"You've completed {int(done_ratio * 100)}% of {q['subject_name']} lessons — ready to test yourself!"
            category = "ready_quiz"
        elif best is None and q["difficulty"] == "Beginner":
            priority = 70
            reason = f"Great starting diagnostic quiz for {q['subject_name']}."
            category = "diagnostic"
        elif best is not None and best >= 85:
            continue  # Already mastered

        recs.append({
            "id": f"quiz-{qid}",
            "type": "quiz",
            "target_id": qid,
            "title": q["title"],
            "subject_id": sid,
            "subject_name": q["subject_name"],
            "subject_color": q["subject_color"],
            "difficulty": q["difficulty"],
            "est_minutes": q["time_limit_mins"],
            "question_count": q["question_count"],
            "best_score": round(best, 1) if best is not None else None,
            "category": category,
            "priority": round(priority, 1),
            "reason": reason,
            "action_label": "Retake Quiz" if best is not None else "Start Quiz",
            "route": f"#/quiz/{qid}",
        })

    # Include top weak-topic AI tutor recommendation
    for wt in weak_topics[:2]:
        recs.append({
            "id": f"tutor-{wt['subject_id']}-{wt['topic_tag']}",
            "type": "tutor",
            "target_id": wt["subject_id"],
            "title": f"Ask StudyAI Tutor: {wt['topic_tag']}",
            "subject_id": wt["subject_id"],
            "subject_name": wt["subject_name"],
            "subject_color": subj_map[wt["subject_id"]]["color"] if wt["subject_id"] in subj_map else "#6366f1",
            "difficulty": "Adaptive",
            "est_minutes": 5,
            "category": "ai_coach",
            "priority": round(94 - wt["accuracy_pct"] * 0.2, 1),
            "reason": f"Only {wt['accuracy_pct']}% accuracy on {wt['topic_tag']} across {wt['attempts']} question(s).",
            "suggested_prompt": wt["suggested_prompt"],
            "action_label": "Ask AI Tutor",
            "route": "#/tutor",
        })

    recs.sort(key=lambda r: r["priority"], reverse=True)

    # Subject mastery summary
    mastery = []
    for s in subjects:
        sid = s["id"]
        mat_total = subject_mat_total[sid]
        mat_done = subject_mat_done[sid]
        scores = subject_scores.get(sid, [])
        avg_quiz = round(sum(scores) / len(scores), 1) if scores else 0.0
        comp_pct = round((mat_done / mat_total) * 100, 1) if mat_total else 0.0
        if scores:
            overall = round(avg_quiz * 0.65 + comp_pct * 0.35, 1)
        else:
            overall = round(comp_pct * 0.6, 1)
        status = (
            "Mastered" if overall >= 82 else
            "On Track" if overall >= 55 else
            "Needs Focus" if scores else
            "Not Started"
        )
        mastery.append({
            "subject_id": sid,
            "name": s["name"],
            "slug": s["slug"],
            "color": s["color"],
            "icon": s["icon"],
            "difficulty": s["difficulty"],
            "materials_done": mat_done,
            "materials_total": mat_total,
            "completion_pct": comp_pct,
            "avg_quiz_score": avg_quiz if scores else None,
            "quiz_attempts": len(scores),
            "mastery_pct": overall,
            "status": status,
        })

    return {
        "recommendations": recs[:10],
        "weak_topics": weak_topics[:6],
        "subject_mastery": mastery,
        "summary_insight": _build_summary_insight(mastery, weak_topics, len(attempts)),
    }


def _build_summary_insight(mastery: list, weak_topics: list, total_attempts: int) -> str:
    if total_attempts == 0:
        return "Welcome! Take a diagnostic quiz or complete your first lesson to unlock adaptive topic targeting."
    if weak_topics:
        wt = weak_topics[0]
        return f"Focus priority: {wt['topic_tag']} in {wt['subject_name']} ({wt['accuracy_pct']}% accuracy). Review the matched lesson and ask the AI Tutor for a worked example."
    strong = sorted([m for m in mastery if m["quiz_attempts"] > 0], key=lambda x: x["mastery_pct"], reverse=True)
    if strong:
        top = strong[0]
        return f"Strong momentum! Your top subject is {top['name']} at {top['mastery_pct']}% mastery. Keep exploring new lessons to level up."
    return "Consistent progress! Continue your next recommended lesson to maintain your study streak."
