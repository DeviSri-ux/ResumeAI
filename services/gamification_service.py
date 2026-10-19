"""
ResumeAI Gamification, Progress Tracking & Daily Learning Loop Service.
Ensures XP, Streaks, Avatars, Badges, and 3 Separate Daily Goals (Study, Practice, Quiz)
are derived 100% dynamically from actual user activity in the database, with zero fake/hardcoded progress.
"""

import sqlite3
from datetime import date, datetime, timedelta, timezone
from typing import Dict, Any, List, Optional
from database.db import get_db_connection
from services.adaptive_learning.evidence_engine import CANONICAL_TOPICS_CATALOG


AVATAR_CATALOG = [
    {
        "id": "starter_scholar",
        "name": "Starter Scholar",
        "icon": "🎓",
        "description": "Default starter avatar for every registered learner.",
        "condition": "Starting your learning journey.",
        "default_unlocked": True
    },
    {
        "id": "career_architect",
        "name": "Career Architect",
        "icon": "🌟",
        "description": "Unlocked by analyzing your resume and establishing your verified career roadmap.",
        "condition": "Analyze resume & build career roadmap.",
        "default_unlocked": False
    },
    {
        "id": "practice_pioneer",
        "name": "Practice Pioneer",
        "icon": "🚀",
        "description": "Unlocked by completing 5 or more interactive practice exercises.",
        "condition": "Complete 5 interactive practice exercises.",
        "default_unlocked": False
    },
    {
        "id": "quiz_ace",
        "name": "Speed Spark / Quiz Ace",
        "icon": "⚡",
        "description": "Unlocked by scoring 80% or higher on any benchmark diagnostic quiz.",
        "condition": "Score >= 80% on any diagnostic quiz.",
        "default_unlocked": False
    },
    {
        "id": "streak_warrior",
        "name": "Streak Flame",
        "icon": "🔥",
        "description": "Unlocked by maintaining an active consecutive learning streak of 3 or more days.",
        "condition": "Achieve a 3-day learning streak.",
        "default_unlocked": False
    },
    {
        "id": "daily_triad",
        "name": "Champion Crown",
        "icon": "👑",
        "description": "Unlocked by completing the Daily Learning Triad (Study + Practice + Quiz) in a single day.",
        "condition": "Complete Study, Practice, and Quiz goals today.",
        "default_unlocked": False
    }
]


def init_gamification_tables():
    """Ensure gamification and daily triad tracking tables exist."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_avatars (
                user_id TEXT NOT NULL,
                avatar_id TEXT NOT NULL,
                unlocked_at TEXT NOT NULL,
                unlock_reason TEXT NOT NULL,
                PRIMARY KEY(user_id, avatar_id)
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_daily_goals_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                goal_date TEXT NOT NULL,
                goal_type TEXT NOT NULL,
                topic_id TEXT NOT NULL,
                progress_percentage REAL DEFAULT 0.0,
                performance_score REAL DEFAULT 0.0,
                is_completed INTEGER DEFAULT 0,
                completed_at TEXT,
                UNIQUE(user_id, goal_date, goal_type)
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                activity_type TEXT NOT NULL,
                topic_id TEXT,
                xp_earned INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );
        """)
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()


def resolve_today_learning_topic(user_id: str, submission_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Determine today's required learning topic following the strict product hierarchy:
    Resume -> Target Job -> Verified Skills -> Skill Gaps (DO FIRST) -> Roadmap Stage -> Canonical Topic.
    Synchronized with compute_daily_learning_focus to guarantee 100% objective consistency across
    Dashboard, Career Intelligence, Study Center, Practice Center, and Quiz Center.
    """
    init_gamification_tables()
    topic_map = {t["canonical_id"]: t for t in CANONICAL_TOPICS_CATALOG}

    try:
        from services.study_center.daily_focus_engine import compute_daily_learning_focus
        focus = compute_daily_learning_focus(user_id, submission_id)

        if focus:
            for c_topic in CANONICAL_TOPICS_CATALOG:
                if (c_topic.get("study_topic_id") == focus.topic_id or
                    c_topic.get("canonical_id") in focus.topic_id or
                    c_topic.get("slug") == focus.topic_slug or
                    (c_topic.get("title") and c_topic["title"].lower() in focus.topic_title.lower()) or
                    (focus.topic_title and focus.topic_title.lower() in c_topic.get("title", "").lower())):
                    res = c_topic.copy()
                    res["title"] = focus.topic_title
                    res["study_topic_id"] = focus.topic_id
                    res["study_url"] = focus.study_url
                    res["practice_url"] = focus.practice_url
                    res["quiz_url"] = focus.quiz_url
                    res["reason"] = focus.reason
                    return res

            canon_id = focus.topic_slug or focus.topic_id.replace("topic-", "")
            return {
                "canonical_id": canon_id,
                "domain": focus.domain,
                "title": focus.topic_title,
                "slug": focus.topic_slug,
                "study_topic_id": focus.topic_id,
                "practice_topic_id": focus.topic_id.replace("topic-", "prac-"),
                "quiz_topic_id": focus.topic_id.replace("topic-", "quiz-"),
                "patterns": [],
                "study_url": focus.study_url,
                "practice_url": focus.practice_url,
                "quiz_url": focus.quiz_url,
                "default_rationale": focus.reason,
                "reason": focus.reason
            }
    except Exception:
        pass

    # Default universal required baseline
    return topic_map.get("sql-joins", CANONICAL_TOPICS_CATALOG[0])


def get_user_daily_learning_goals(user_id: str, submission_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Generates and tracks 3 SEPARATE daily learning goals on the SAME roadmap topic:
    1. Study Goal: Study Understanding %, reading progress
    2. Practice Goal: Practice Performance %, questions completed
    3. Quiz Goal: Quiz Score %, diagnostic assessment completed
    """
    init_gamification_tables()
    topic = resolve_today_learning_topic(user_id, submission_id)
    canonical_id = topic["canonical_id"]
    topic_title = topic["title"]
    today_str = date.today().isoformat()

    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # ---------------------------------------------------------------------
        # 1. Study Daily Goal
        # ---------------------------------------------------------------------
        study_topic_id = topic.get("study_topic_id") or f"topic-{canonical_id}"
        cursor.execute(
            "SELECT read_completed, practice_completed, check_completed, mastery_percentage, status, last_studied_at "
            "FROM study_user_progress WHERE user_id = ? AND topic_id = ?",
            (user_id, study_topic_id)
        )
        study_row = cursor.fetchone()

        study_reading_pct = 0.0
        study_understanding = 0.0
        study_completed = False
        study_label = "0% / 100%"
        if study_row:
            study_understanding = float(study_row["mastery_percentage"] or 0.0)
            has_read = bool(study_row["read_completed"])
            has_check = bool(study_row["check_completed"]) or study_understanding >= 70.0
            is_mastered = (study_row["status"] == "completed") or (has_read and has_check and study_understanding >= 70.0)

            if is_mastered:
                study_reading_pct = 100.0
                study_completed = True
                study_label = "100% (Completed)"
            elif has_read:
                # Reading completed, knowledge check/mastery pending: honest 50%
                study_reading_pct = 50.0
                study_completed = False
                study_label = "50% (Reading done, Check pending)"
            else:
                study_reading_pct = 0.0
                study_completed = False
                study_label = "0% / 100%"

        study_goal = {
            "title": f"{topic_title} — Deep Study",
            "topic_id": study_topic_id,
            "topic_title": topic_title,
            "domain": topic.get("domain", "Engineering"),
            "target_description": "Complete conceptual breakdown & knowledge check",
            "progress_percentage": round(study_reading_pct, 1),
            "progress_label": study_label,
            "metric_value": round(study_understanding, 1),
            "metric_label": "Study Understanding",
            "is_completed": study_completed,
            "action_url": f"/study/topic/{study_topic_id}",
            "action_label": "Resume Study →" if study_reading_pct > 0 else "Start Study →"
        }

        # ---------------------------------------------------------------------
        # 2. Practice Daily Goal
        # ---------------------------------------------------------------------
        practice_topic_id = topic.get("practice_topic_id") or f"prac-{canonical_id}"
        cursor.execute(
            "SELECT count(*) as attempted, sum(case when is_correct = 1 then 1 else 0 end) as correct "
            "FROM practice_attempts WHERE user_id = ? AND date(created_at) = ?",
            (user_id, today_str)
        )
        prac_today_row = cursor.fetchone()

        attempted_today = (prac_today_row["attempted"] or 0) if prac_today_row else 0
        correct_today = (prac_today_row["correct"] or 0) if prac_today_row else 0

        target_prac_questions = 5
        # Only exercises attempted TODAY count toward today's daily goal
        if attempted_today > 0:
            effective_prac_count = min(attempted_today, target_prac_questions)
            prac_performance = round((correct_today / attempted_today) * 100.0, 1) if attempted_today > 0 else 0.0
            prac_completed = (attempted_today >= target_prac_questions)
        else:
            effective_prac_count = 0
            prac_performance = 0.0
            prac_completed = False

        prac_pct = min(100.0, round((effective_prac_count / target_prac_questions) * 100.0, 1))

        practice_goal = {
            "title": f"{topic_title} Practice",
            "topic_id": practice_topic_id,
            "topic_title": topic_title,
            "domain": topic.get("domain", "Engineering"),
            "target_description": f"Complete {target_prac_questions} interactive problem-solving exercises",
            "progress_percentage": prac_pct,
            "progress_label": f"{effective_prac_count} / {target_prac_questions} questions",
            "metric_value": prac_performance,
            "metric_label": "Practice Performance",
            "is_completed": prac_completed,
            "action_url": f"/practice/topic/{practice_topic_id}",
            "action_label": "Continue Practice →" if effective_prac_count > 0 else "Start Practice →"
        }

        # ---------------------------------------------------------------------
        # 3. Quiz Daily Goal
        # ---------------------------------------------------------------------
        quiz_topic_id = topic.get("quiz_topic_id") or f"quiz-{canonical_id}"
        target_quiz_questions = 5

        # Check today's quiz session for this topic
        cursor.execute(
            "SELECT total_questions, score, accuracy, status "
            "FROM quiz_sessions WHERE user_id = ? AND (topic_id = ? OR topic_id = 'mixed') AND date(started_at) = ? "
            "ORDER BY started_at DESC LIMIT 1",
            (user_id, quiz_topic_id, today_str)
        )
        quiz_sess_row = cursor.fetchone()

        quiz_score = 0.0
        quiz_completed = False
        quiz_answered = 0
        if quiz_sess_row:
            quiz_score = round(float(quiz_sess_row["score"] or 0.0), 1)
            quiz_completed = (quiz_sess_row["status"] == "completed")
            total_q = quiz_sess_row["total_questions"] or 0
            quiz_answered = total_q if quiz_completed else 0

        quiz_pct = min(100.0, round((quiz_answered / target_quiz_questions) * 100.0, 1)) if target_quiz_questions else 0.0

        quiz_goal = {
            "title": f"{topic_title} Diagnostic Quiz",
            "topic_id": quiz_topic_id,
            "topic_title": topic_title,
            "domain": topic.get("domain", "Engineering"),
            "target_description": f"Complete {target_quiz_questions}-question diagnostic assessment",
            "progress_percentage": quiz_pct,
            "progress_label": f"{quiz_answered} / {target_quiz_questions} questions",
            "metric_value": quiz_score,
            "metric_label": "Quiz Score",
            "is_completed": quiz_completed,
            "action_url": f"/quiz/topic/{quiz_topic_id}",
            "action_label": "Continue Quiz →" if quiz_answered > 0 else "Start Quiz →"
        }

        # Idempotently record today's daily goals state in user_daily_goals_history
        now_iso = datetime.now(timezone.utc).isoformat()
        for g_type, g_obj in [('study', study_goal), ('practice', practice_goal), ('quiz', quiz_goal)]:
            cursor.execute("""
                INSERT INTO user_daily_goals_history (
                    user_id, goal_date, goal_type, topic_id,
                    progress_percentage, performance_score, is_completed, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id, goal_date, goal_type) DO UPDATE SET
                    progress_percentage = excluded.progress_percentage,
                    performance_score = excluded.performance_score,
                    is_completed = excluded.is_completed,
                    completed_at = CASE WHEN excluded.is_completed = 1 AND user_daily_goals_history.completed_at IS NULL THEN excluded.completed_at ELSE user_daily_goals_history.completed_at END
            """, (
                user_id, today_str, g_type, g_obj['topic_id'],
                g_obj['progress_percentage'], g_obj['metric_value'],
                1 if g_obj['is_completed'] else 0,
                now_iso if g_obj['is_completed'] else None
            ))
        conn.commit()

        all_completed = study_completed and prac_completed and quiz_completed
        completed_count = sum([1 for g in [study_completed, prac_completed, quiz_completed] if g])

        return {
            "topic": topic,
            "study_goal": study_goal,
            "practice_goal": practice_goal,
            "quiz_goal": quiz_goal,
            "all_completed": all_completed,
            "completed_count": completed_count,
            "total_goals": 3
        }
    finally:
        conn.close()


def get_user_activity_dates(user_id: str) -> List[str]:
    """Retrieve distinct dates (YYYY-MM-DD) on which the user completed actual learning activity."""
    conn = get_db_connection()
    dates_set = set()
    try:
        cursor = conn.cursor()
        # Study activity dates (last_studied_at is the actual column name)
        cursor.execute(
            "SELECT DISTINCT date(last_studied_at) as dt FROM study_user_progress "
            "WHERE user_id = ? AND (read_completed = 1 OR practice_completed = 1 OR check_completed = 1 OR mastery_percentage > 0)",
            (user_id,)
        )
        for r in cursor.fetchall():
            if r["dt"]:
                dates_set.add(r["dt"])

        # Practice session dates (started_at is actual column)
        cursor.execute("SELECT DISTINCT date(started_at) as dt FROM practice_sessions WHERE user_id = ?", (user_id,))
        for r in cursor.fetchall():
            if r["dt"]:
                dates_set.add(r["dt"])

        # Practice attempts
        cursor.execute("SELECT DISTINCT date(created_at) as dt FROM practice_attempts WHERE user_id = ?", (user_id,))
        for r in cursor.fetchall():
            if r["dt"]:
                dates_set.add(r["dt"])

        # Quiz sessions (started_at is actual column)
        cursor.execute("SELECT DISTINCT date(started_at) as dt FROM quiz_sessions WHERE user_id = ?", (user_id,))
        for r in cursor.fetchall():
            if r["dt"]:
                dates_set.add(r["dt"])

        return sorted(list(dates_set), reverse=True)
    finally:
        conn.close()


def calculate_real_user_streak(user_id: str) -> int:
    """
    Computes strict, empirical learning streak from consecutive active activity dates.
    Returns 0 if the user has no qualifying learning activity today or yesterday.
    """
    active_dates = get_user_activity_dates(user_id)
    if not active_dates:
        return 0

    today = date.today()
    today_str = today.isoformat()
    yesterday_str = (today - timedelta(days=1)).isoformat()

    # If neither today nor yesterday has activity, streak is 0
    if today_str not in active_dates and yesterday_str not in active_dates:
        return 0

    # Start counting backwards from anchor
    current_check = today if today_str in active_dates else (today - timedelta(days=1))
    streak = 0

    active_set = set(active_dates)
    while current_check.isoformat() in active_set:
        streak += 1
        current_check -= timedelta(days=1)

    return streak


def calculate_real_user_xp(user_id: str, submission_id: Optional[str] = None) -> int:
    """
    Calculates empirical XP earned exclusively from verified completed actions:
    - Study reading and mastery
    - Practice exercises and completed sessions
    - Quiz correct answers and completed benchmarks
    - Daily triad completion bonuses
    - Career roadmap initialization
    Returns 0 if no actions exist.
    """
    conn = get_db_connection()
    total_xp = 0
    try:
        cursor = conn.cursor()

        # 1. Study XP (read_completed=1 -> 40 XP, partial mastery -> 20 XP)
        cursor.execute(
            "SELECT sum(case when status = 'completed' or read_completed = 1 then 40 "
            "when mastery_percentage >= 50 then 20 else 0 end) as xp "
            "FROM study_user_progress WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        if row and row["xp"]:
            total_xp += int(row["xp"])

        # 2. Practice XP (10 XP per correct exercise, 25 XP per completed session)
        cursor.execute(
            "SELECT count(*) as correct_att FROM practice_attempts WHERE user_id = ? AND is_correct = 1",
            (user_id,)
        )
        row = cursor.fetchone()
        if row and row["correct_att"]:
            total_xp += int(row["correct_att"]) * 10

        cursor.execute(
            "SELECT count(*) as comp_sess FROM practice_sessions WHERE user_id = ? AND status = 'completed'",
            (user_id,)
        )
        row = cursor.fetchone()
        if row and row["comp_sess"]:
            total_xp += int(row["comp_sess"]) * 25

        # 3. Quiz XP (score is 0-100 pct, use accuracy col; 50 XP for score >= 80)
        cursor.execute(
            "SELECT count(*) as total_sess, "
            "sum(case when score >= 80 and status = 'completed' then 1 else 0 end) as high_scores "
            "FROM quiz_sessions WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        if row:
            if row["high_scores"]:
                total_xp += int(row["high_scores"]) * 50
            # Also count quiz attempts (quiz_attempts table)
        cursor.execute(
            "SELECT count(*) as corr FROM quiz_attempts WHERE user_id = ? AND is_correct = 1",
            (user_id,)
        )
        row = cursor.fetchone()
        if row and row["corr"]:
            total_xp += int(row["corr"]) * 10

        # 4. Resume & Career Intelligence milestone (50 XP)
        if submission_id:
            cursor.execute("SELECT status FROM submissions WHERE id = ?", (submission_id,))
            s_row = cursor.fetchone()
            if s_row and s_row["status"] == "completed":
                total_xp += 50

        return total_xp
    finally:
        conn.close()


def get_user_badges(user_id: str, submission_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Determine dynamic badges earned based on verified database activity."""
    conn = get_db_connection()
    badges = []
    try:
        cursor = conn.cursor()

        # 1. Resume / Career Builder Badge
        if submission_id:
            cursor.execute("SELECT status FROM submissions WHERE id = ?", (submission_id,))
            s_row = cursor.fetchone()
            if s_row and s_row["status"] == "completed":
                badges.append({
                    "id": "badge_career_builder",
                    "title": "Career Blueprint Verified",
                    "icon": "🗺️",
                    "description": "Uploaded resume and generated verified career roadmap."
                })

        # 2. Practice Explorer
        cursor.execute("SELECT count(*) as c FROM practice_attempts WHERE user_id = ?", (user_id,))
        p_row = cursor.fetchone()
        if p_row and p_row["c"] >= 5:
            badges.append({
                "id": "badge_practice_pioneer",
                "title": "Hands-On Pioneer",
                "icon": "🧪",
                "description": "Solved 5+ hands-on technical practice exercises."
            })

        # 3. Quiz Ace (score is the percentage col in quiz_sessions)
        cursor.execute("SELECT count(*) as c FROM quiz_sessions WHERE user_id = ? AND score >= 80 AND status = 'completed'", (user_id,))
        q_row = cursor.fetchone()
        if q_row and q_row["c"] >= 1:
            badges.append({
                "id": "badge_quiz_ace",
                "title": "Benchmark Ace",
                "icon": "⚡",
                "description": "Scored 80% or higher on a diagnostic assessment."
            })

        # 4. Study Scholar (read_completed = 1 means fully read)
        cursor.execute("SELECT count(*) as c FROM study_user_progress WHERE user_id = ? AND read_completed = 1", (user_id,))
        st_row = cursor.fetchone()
        if st_row and st_row["c"] >= 1:
            badges.append({
                "id": "badge_deep_scholar",
                "title": "Deep Concept Scholar",
                "icon": "📖",
                "description": "Completed full deep study on a curriculum topic."
            })

        # 5. Streak Warrior
        streak = calculate_real_user_streak(user_id)
        if streak >= 3:
            badges.append({
                "id": "badge_streak_warrior",
                "title": "Momentum Builder",
                "icon": "🔥",
                "description": "Maintained an active 3-day learning streak."
            })

        return badges
    finally:
        conn.close()


def get_user_avatar_collection(user_id: str, submission_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Evaluates real avatar ownership state.
    Avatars are strictly locked (🔒) until their explicit completion condition is met.
    """
    init_gamification_tables()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # Query existing unlock records
        cursor.execute("SELECT avatar_id, unlocked_at, unlock_reason FROM user_avatars WHERE user_id = ?", (user_id,))
        unlocked_map = {r["avatar_id"]: dict(r) for r in cursor.fetchall()}

        now_iso = datetime.now(timezone.utc).isoformat()

        # Automatic check: starter scholar is always unlocked
        if "starter_scholar" not in unlocked_map:
            cursor.execute(
                "INSERT OR IGNORE INTO user_avatars (user_id, avatar_id, unlocked_at, unlock_reason) VALUES (?, ?, ?, ?)",
                (user_id, "starter_scholar", now_iso, "Welcome to ResumeAI!")
            )
            unlocked_map["starter_scholar"] = {"avatar_id": "starter_scholar", "unlocked_at": now_iso, "unlock_reason": "Welcome to ResumeAI!"}

        # Check career architect (resume uploaded)
        if submission_id and "career_architect" not in unlocked_map:
            cursor.execute("SELECT status FROM submissions WHERE id = ?", (submission_id,))
            s_row = cursor.fetchone()
            if s_row and s_row["status"] == "completed":
                cursor.execute(
                    "INSERT OR IGNORE INTO user_avatars (user_id, avatar_id, unlocked_at, unlock_reason) VALUES (?, ?, ?, ?)",
                    (user_id, "career_architect", now_iso, "Verified Career Roadmap Established")
                )
                unlocked_map["career_architect"] = {"avatar_id": "career_architect", "unlocked_at": now_iso, "unlock_reason": "Verified Career Roadmap Established"}

        # Check practice pioneer (>= 5 practice questions)
        if "practice_pioneer" not in unlocked_map:
            cursor.execute("SELECT count(*) as c FROM practice_attempts WHERE user_id = ?", (user_id,))
            p_row = cursor.fetchone()
            if p_row and p_row["c"] >= 5:
                cursor.execute(
                    "INSERT OR IGNORE INTO user_avatars (user_id, avatar_id, unlocked_at, unlock_reason) VALUES (?, ?, ?, ?)",
                    (user_id, "practice_pioneer", now_iso, "Completed 5 Practice Exercises")
                )
                unlocked_map["practice_pioneer"] = {"avatar_id": "practice_pioneer", "unlocked_at": now_iso, "unlock_reason": "Completed 5 Practice Exercises"}

        # Check quiz ace (>= 80% score on any completed quiz)
        if "quiz_ace" not in unlocked_map:
            cursor.execute("SELECT count(*) as c FROM quiz_sessions WHERE user_id = ? AND score >= 80 AND status = 'completed'", (user_id,))
            q_row = cursor.fetchone()
            if q_row and q_row["c"] >= 1:
                cursor.execute(
                    "INSERT OR IGNORE INTO user_avatars (user_id, avatar_id, unlocked_at, unlock_reason) VALUES (?, ?, ?, ?)",
                    (user_id, "quiz_ace", now_iso, "Scored >= 80% on Diagnostic Quiz")
                )
                unlocked_map["quiz_ace"] = {"avatar_id": "quiz_ace", "unlocked_at": now_iso, "unlock_reason": "Scored >= 80% on Diagnostic Quiz"}

        conn.commit()

        # Check streak warrior (streak >= 3)
        if "streak_warrior" not in unlocked_map:
            streak = calculate_real_user_streak(user_id)
            if streak >= 3:
                cursor.execute(
                    "INSERT OR IGNORE INTO user_avatars (user_id, avatar_id, unlocked_at, unlock_reason) VALUES (?, ?, ?, ?)",
                    (user_id, "streak_warrior", now_iso, "Maintained 3-Day Learning Streak")
                )
                conn.commit()
                unlocked_map["streak_warrior"] = {"avatar_id": "streak_warrior", "unlocked_at": now_iso, "unlock_reason": "Maintained 3-Day Learning Streak"}

        # Check daily triad (all 3 goals completed today)
        if "daily_triad" not in unlocked_map:
            goals = get_user_daily_learning_goals(user_id, submission_id)
            if goals.get("all_completed"):
                cursor.execute(
                    "INSERT OR IGNORE INTO user_avatars (user_id, avatar_id, unlocked_at, unlock_reason) VALUES (?, ?, ?, ?)",
                    (user_id, "daily_triad", now_iso, "Completed All 3 Daily Goals Today")
                )
                conn.commit()
                unlocked_map["daily_triad"] = {"avatar_id": "daily_triad", "unlocked_at": now_iso, "unlock_reason": "Completed All 3 Daily Goals Today"}

        conn.commit()

        # Build full avatar collection with locked vs unlocked flags
        collection = []
        for av in AVATAR_CATALOG:
            av_copy = av.copy()
            if av["id"] in unlocked_map:
                av_copy["is_unlocked"] = True
                av_copy["unlocked_at"] = unlocked_map[av["id"]].get("unlocked_at")
                av_copy["status_label"] = "✓ Unlocked"
            else:
                av_copy["is_unlocked"] = False
                av_copy["unlocked_at"] = None
                av_copy["status_label"] = "🔒 Locked"
            collection.append(av_copy)

        unlocked_count = sum(1 for a in collection if a["is_unlocked"])

        # Check if user has an active selected avatar
        cursor.execute("PRAGMA table_info(users)")
        has_avatar_col = any(r["name"] == "avatar_id" for r in cursor.fetchall())
        user_avatar_id = "starter_scholar"
        if has_avatar_col:
            cursor.execute("SELECT avatar_id FROM users WHERE id = ?", (user_id,))
            u_row = cursor.fetchone()
            if u_row and u_row["avatar_id"]:
                user_avatar_id = u_row["avatar_id"]

        selected_avatar = next((a for a in collection if a["id"] == user_avatar_id and a["is_unlocked"]), None)
        primary_avatar = selected_avatar or next((a for a in collection if a["is_unlocked"]), AVATAR_CATALOG[0])

        for a in collection:
            a["is_selected"] = (a["id"] == primary_avatar["id"])

        return {
            "avatars": collection,
            "unlocked_count": unlocked_count,
            "total_count": len(AVATAR_CATALOG),
            "primary_avatar": primary_avatar,
            "selected_avatar_id": primary_avatar["id"]
        }
    finally:
        conn.close()


def get_full_dashboard_gamification(user_id: str, submission_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Consolidates real streaks, XP, avatars, badges, and 3 daily goals into a single truthful state for the dashboard.
    """
    streak_days = calculate_real_user_streak(user_id)
    total_xp = calculate_real_user_xp(user_id, submission_id)
    badges = get_user_badges(user_id, submission_id)
    avatar_data = get_user_avatar_collection(user_id, submission_id)
    daily_goals = get_user_daily_learning_goals(user_id, submission_id)

    return {
        "streak_days": streak_days,
        "total_xp": total_xp,
        "badges": badges,
        "badges_count": len(badges),
        "avatars": avatar_data["avatars"],
        "unlocked_avatars_count": avatar_data["unlocked_count"],
        "total_avatars_count": avatar_data["total_count"],
        "primary_avatar": avatar_data["primary_avatar"],
        "daily_goals": daily_goals
    }
