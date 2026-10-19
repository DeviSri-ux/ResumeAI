"""
Live verification for Milestone A.

Uses a throwaway learner id and removes every row it creates, so no real user
data is fabricated or left behind.
"""
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import get_db_connection  # noqa: E402
from database.career_db import save_roadmap  # noqa: E402
from services.career_track.models import Roadmap, RoadmapItem  # noqa: E402
from services.learning_progress import (  # noqa: E402
    get_current_stage,
    get_roadmap_progress,
    get_topic_progress,
    sync_roadmap_stage_status,
)

BASE = 'http://127.0.0.1:5000'
TMP_USER = '__milestone_a_live_probe__'
TMP_SUB = 'sub-__milestone_a_live_probe__'
STAGE_TOPIC = 'topic-sql-joins'

STAGE_LEARN = [
    'SQL JOINs: Combining Relational Data',
    'Binary Trees & Traversals',
    'Git Branching, Merges & Conflict Resolution',
    'RESTful APIs: HTTP Methods & Status Codes',
    'Python OOP: Classes, Objects & Encapsulation',
    'React Components, Props & Hooks',
    'Pandas DataFrames, Indexing & Aggregations',
]


def cleanup():
    conn = get_db_connection()
    try:
        for table, key, value in [
            ('study_user_progress', 'user_id', TMP_USER),
            ('practice_user_topic_progress', 'user_id', TMP_USER),
            ('quiz_sessions', 'user_id', TMP_USER),
            ('roadmap_items', 'submission_id', TMP_SUB),
            ('roadmaps', 'submission_id', TMP_SUB),
            ('user_progress', 'submission_id', TMP_SUB),
            ('submissions', 'id', TMP_SUB),
        ]:
            conn.execute(f'DELETE FROM {table} WHERE {key} = ?', (value,))
        conn.commit()
    finally:
        conn.close()


def setup():
    cleanup()
    conn = get_db_connection()
    try:
        conn.execute(
            '''INSERT INTO submissions (id, original_filename, stored_filename, file_path,
                   file_size, file_type, target_role, status, created_at, user_id)
               VALUES (?, 'probe.pdf', 'probe.pdf', '/tmp/probe.pdf', 10, 'pdf',
                       'Data Scientist', 'completed', datetime('now'), ?)''',
            (TMP_SUB, TMP_USER))
        conn.commit()
    finally:
        conn.close()

    stages = [
        RoadmapItem(
            id=f'{TMP_SUB}-{n}', submission_id=TMP_SUB, stage_number=n,
            stage_title=f'Stage {n}', what='w', why='y', learn=[STAGE_LEARN[n - 1]],
            practice=['apply it'], build='n/a', resume_action='n/a',
            completion_condition='evidence', status='not_started', completed_at=None)
        for n in range(1, 8)
    ]
    save_roadmap(Roadmap(submission_id=TMP_SUB, target_role='Data Scientist',
                         current_stage=1, total_stages=7, stages=stages))


def seed_full_evidence():
    from services.career_track.topic_registry import resolve_topic_by_keyword
    resolved = resolve_topic_by_keyword(STAGE_TOPIC) or {}
    conn = get_db_connection()
    try:
        conn.execute(
            '''INSERT OR REPLACE INTO study_user_progress
               (id, user_id, topic_id, status, current_level, read_completed,
                practice_completed, check_completed, mastery_percentage,
                understanding_score, practice_score, check_score, last_studied_at)
               VALUES (?, ?, ?, 'completed', 'intermediate', 1, 1, 1, 90.0, 90.0, 90.0, 90.0, datetime('now'))''',
            (f'sp-{TMP_USER}', TMP_USER, STAGE_TOPIC))
        conn.execute(
            '''INSERT OR REPLACE INTO practice_user_topic_progress
               (id, user_id, topic_id, mastery_percentage, total_exercises_attempted,
                total_exercises_correct, best_accuracy, recent_accuracy,
                total_time_seconds, last_practiced_at)
               VALUES (?, ?, ?, 95.0, 5, 5, 95.0, 95.0, 0, datetime('now'))''',
            (f'pp-{TMP_USER}', TMP_USER, resolved.get('practice_id', STAGE_TOPIC)))
        conn.execute(
            '''INSERT OR REPLACE INTO quiz_sessions
               (id, user_id, topic_id, quiz_type, difficulty, total_questions,
                current_question_index, score, accuracy, status, started_at,
                completed_at, time_spent_seconds, xp_earned, question_ids_json,
                result_summary_json)
               VALUES (?, ?, ?, 'topic', 'Intermediate', 10, 10, 9, 90.0, 'completed',
                       datetime('now'), datetime('now'), 60, 10, '[]', '{}')''',
            (f'qs-{TMP_USER}', TMP_USER, resolved.get('quiz_id', STAGE_TOPIC)))
        conn.commit()
    finally:
        conn.close()


def main():
    print('=' * 70)
    print('MILESTONE A - LIVE VERIFICATION')
    print('=' * 70)

    h = requests.get(f'{BASE}/health', timeout=30).json()
    print(f"health: {h.get('status')} | {h.get('version')} | {h.get('build')}\n")

    s = requests.Session()
    s.post(f'{BASE}/auth/login', json={'email': 'navprobe@example.com', 'password': 'Passw0rd!23'},
           headers={'X-Requested-With': 'XMLHttpRequest'}, timeout=30)
    print('route status:')
    for p in ['/dashboard', '/roadmap', '/study', '/practice', '/quiz']:
        print(f'  {p:14} {s.get(BASE + p, timeout=30).status_code}')

    setup()
    try:
        print('\n--- before any learning evidence ---')
        prog = get_roadmap_progress(TMP_USER, TMP_SUB)
        print(f"  stages={len(prog['stages'])} current={prog['current_stage']} "
              f"total={prog['total_stages']}")
        print(f"  stage1 status={prog['stages'][0]['status']}")
        print(f"  topic state={get_topic_progress(TMP_USER, STAGE_TOPIC)['state']}")

        seed_full_evidence()
        print('\n--- after study + practice + quiz evidence (written by 3 centers) ---')
        tp = get_topic_progress(TMP_USER, STAGE_TOPIC)
        print(f"  study   : {tp['study']['status']} mastery={tp['study']['mastery_percentage']}")
        print(f"  practice: {tp['practice']['total_exercises_attempted']} attempts "
              f"accuracy={tp['practice']['best_accuracy']}")
        print(f"  quiz    : {tp['quiz']['sessions_completed']} sessions "
              f"best={tp['quiz']['best_accuracy']}")
        print(f"  shared state: {tp['state']}")

        synced = sync_roadmap_stage_status(TMP_USER, TMP_SUB)
        print('\n--- roadmap after shared sync ---')
        for st in synced['stages'][:3]:
            print(f"  stage {st['stage']}: {st['status']} "
                  f"({st['completed_topics']}/{len(st['required_topics'])} topics)")
        print(f"  current_stage={synced['current_stage']} total={synced['total_stages']}")
        print(f"  get_current_stage()={get_current_stage(TMP_USER, TMP_SUB)}")

        # every center must agree on the same learning unit
        print('\n--- cross-center agreement on the same unit ---')
        for name, uid in [('probe learner', TMP_USER), ('other learner', 'navprobe@example.com')]:
            print(f"  {name:16} topic-sql-joins -> {get_topic_progress(uid, STAGE_TOPIC)['state']}")
    finally:
        cleanup()
        print('\ncleanup: all probe rows removed')


if __name__ == '__main__':
    main()
