"""
HTTP-level tests for the roadmap-driven Study, Practice and Quiz routes.

Verifies the routes in ``routes/roadmap_learning_routes.py``:

1. Every page and API route is registered and reachable.
2. One learner's roadmap is never visible to another learner (HTML and JSON).
3. A concept outside the roadmap is a 404, never a silent render.
4. Evidence posted in one centre is visible from the other two.
5. A quiz result never writes resume evidence.
6. Invalid payloads are rejected rather than stored as progress.
"""

import html

import pytest

from app import create_app


@pytest.fixture(autouse=True)
def isolated_progress(monkeypatch, tmp_path):
    """Send every progress write to a throwaway database.

    Without this the evidence tests would pollute the real learner's progress,
    and each test would see the previous test's numbers.
    """
    import sqlite3

    from services.roadmap_learning import progress as progress_module

    db_path = tmp_path / 'routes_progress.sqlite'
    seed = sqlite3.connect(str(db_path))
    seed.row_factory = sqlite3.Row
    seed.execute('''CREATE TABLE learning_unit_progress (
        id TEXT PRIMARY KEY, user_id TEXT, unit_id TEXT, roadmap_id TEXT,
        stage_number INTEGER, concept_name TEXT, created_at TEXT,
        study_status TEXT DEFAULT 'not_started',
        study_mastery_percentage REAL DEFAULT 0.0,
        study_read_completed INTEGER DEFAULT 0,
        study_check_completed INTEGER DEFAULT 0,
        study_questions_answered INTEGER DEFAULT 0,
        study_questions_correct INTEGER DEFAULT 0,
        practice_attempts INTEGER DEFAULT 0,
        practice_correct INTEGER DEFAULT 0,
        practice_best_accuracy REAL DEFAULT 0.0,
        practice_highest_level INTEGER DEFAULT 0,
        quiz_attempts INTEGER DEFAULT 0,
        quiz_best_accuracy REAL DEFAULT 0.0,
        quiz_best_level TEXT, quiz_best_level_rank INTEGER DEFAULT 0,
        last_activity_at TEXT)''')
    seed.commit()
    seed.close()

    def connect():
        connection = sqlite3.connect(str(db_path))
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(progress_module, 'get_db_connection', connect)


@pytest.fixture
def app_instance():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    return app


@pytest.fixture
def client(app_instance):
    return app_instance.test_client()


@pytest.fixture
def learner(monkeypatch):
    """A self-contained roadmap owned by ``test-learner``.

    Built in-process rather than read from the database, so the route tests do
    not depend on rows another test may have removed.
    """
    from services.roadmap_learning import resolver

    class FakeStage:
        def __init__(self, number, title, learn):
            self.id = f'stage-{number}'
            self.stage_number = number
            self.stage_title = title
            self.learn = learn
            self.what = f'Objective for stage {number}'
            self.why = f'Rationale for stage {number}'
            self.completion_condition = f'Done when stage {number} is done'
            self.practice = ['drill one', 'drill two']
            self.build = f'Build artefact {number}'
            self.resume_action = f'Resume action {number}'

    class FakeRoadmap:
        target_role = 'Full Stack Developer'

    roadmap = FakeRoadmap()
    roadmap.stages = [
        FakeStage(1, 'Stage 1: Frontend Foundations',
                  ['Semantic HTML5 & modern CSS layouts', 'JavaScript DOM events']),
        FakeStage(2, 'Stage 2: Data Modelling',
                  ['Relational modelling', 'B-tree indexing', 'JOIN query planning']),
        FakeStage(3, 'Stage 3: Testing', ['Integration testing with pytest']),
        FakeStage(4, 'Stage 4: Delivery', ['Container builds with Docker']),
        FakeStage(5, 'Stage 5: Architecture',
                  ['System architecture design', 'Interview walk-through']),
        FakeStage(6, 'Stage 6: Evidence', ['Resume evidence standards']),
        FakeStage(7, 'Stage 7: Mastery', ['Full-stack interview mastery']),
    ]

    roadmap_id = 'road-test'
    user_id = 'test-learner'

    monkeypatch.setattr('database.career_db.get_roadmap',
                        lambda rid: roadmap if rid == roadmap_id else None)
    monkeypatch.setattr('database.career_db.get_career_profile', lambda rid: None)
    monkeypatch.setattr('database.career_db.get_skill_gaps', lambda rid: [])
    monkeypatch.setattr(resolver, 'submission_belongs_to_user',
                        lambda rid, uid: rid == roadmap_id and uid == user_id)

    units = resolver.get_learning_units_from_roadmap(user_id, roadmap_id)
    assert units, 'fixture must produce at least one learning unit'

    return {
        'user_id': user_id,
        'roadmap_id': roadmap_id,
        'units': units,
        'first': units[0],
    }


# ---------------------------------------------------------------------------
# 1. Routes exist and render
# ---------------------------------------------------------------------------

def test_all_roadmap_routes_are_registered(app_instance):
    rules = {str(rule.rule) for rule in app_instance.url_map.iter_rules()}
    expected = {
        '/study/roadmap/<roadmap_id>',
        '/study/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>',
        '/practice/roadmap/<roadmap_id>',
        '/practice/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>',
        '/quiz/roadmap/<roadmap_id>',
        '/quiz/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>',
        '/api/roadmap-learning/journey',
        '/api/roadmap-learning/next-step',
        '/api/roadmap-learning/unit',
        '/api/roadmap-learning/practice-set',
        '/api/roadmap-learning/quiz-set',
        '/api/roadmap-learning/study/evidence',
        '/api/roadmap-learning/practice/submit',
        '/api/roadmap-learning/quiz/submit',
    }
    assert expected <= rules, f'missing: {expected - rules}'


def test_study_roadmap_page_renders_all_stages(client, learner):
    resp = client.get(f"/study/roadmap/{learner['roadmap_id']}",
                      query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert 'Your Personalized Learning Roadmap' in body
    assert 'Stage 1' in body


def test_practice_roadmap_page_renders(client, learner):
    resp = client.get(f"/practice/roadmap/{learner['roadmap_id']}",
                      query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert 'Foundation' in body
    assert 'Challenging' in body


def test_quiz_roadmap_page_renders(client, learner):
    resp = client.get(f"/quiz/roadmap/{learner['roadmap_id']}",
                      query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    assert 'Easy' in resp.get_data(as_text=True)


def test_study_concept_page_renders(client, learner):
    unit = learner['first']
    resp = client.get(unit['study_url'],
                      query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert html.escape(unit['concept_name']) in body
    assert 'Common mistakes' in body


def test_practice_concept_page_renders_all_six_levels(client, learner):
    unit = learner['first']
    resp = client.get(unit['practice_url'],
                      query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    for name in ('Foundation', 'Guided Application', 'Standard Problems',
                 'Mixed Problems', 'Interview / Placement', 'Challenging'):
        assert name in body


def test_quiz_concept_page_renders_five_levels(client, learner):
    unit = learner['first']
    resp = client.get(unit['quiz_url'],
                      query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    for level in ('Easy', 'Intermediate', 'Hard', 'Advanced', 'Expert'):
        assert level in body


# ---------------------------------------------------------------------------
# 2. Isolation
# ---------------------------------------------------------------------------

def test_another_learner_gets_404_on_every_page(client, learner):
    rid = learner['roadmap_id']
    for url in (f'/study/roadmap/{rid}',
                f'/practice/roadmap/{rid}',
                f'/quiz/roadmap/{rid}',
                learner['first']['study_url'],
                learner['first']['practice_url'],
                learner['first']['quiz_url']):
        resp = client.get(url, query_string={'user_id': 'not-the-owner'})
        assert resp.status_code == 404, f'{url} leaked to another learner'


def test_another_learner_cannot_read_the_journey_api(client, learner):
    resp = client.get('/api/roadmap-learning/journey', query_string={
        'roadmap_id': learner['roadmap_id'],
        'user_id': 'not-the-owner',
    })

    assert resp.status_code == 404
    assert resp.get_json()['success'] is False


def test_another_learner_cannot_read_the_quiz_bank(client, learner):
    unit = learner['first']
    resp = client.get('/api/roadmap-learning/quiz-set', query_string={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'user_id': 'not-the-owner',
    })

    assert resp.status_code == 404


def test_another_learner_cannot_post_evidence(client, learner):
    unit = learner['first']
    resp = client.post('/api/roadmap-learning/quiz/submit', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'accuracy': 100.0,
        'user_id': 'not-the-owner',
    })

    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# 3. Unknown concepts are rejected
# ---------------------------------------------------------------------------

def test_unknown_concept_is_404(client, learner):
    unit = learner['first']
    bogus = unit['study_url'].replace(unit['concept_id'], 'concept-99')

    assert client.get(bogus,
                      query_string={'user_id': learner['user_id']}).status_code == 404


def test_unknown_stage_is_404(client, learner):
    unit = learner['first']
    bogus = unit['study_url'].replace(
        f"/stage/{unit['stage_number']}/", '/stage/99/')

    assert client.get(bogus,
                      query_string={'user_id': learner['user_id']}).status_code == 404


def test_non_numeric_stage_is_a_400(client, learner):
    unit = learner['first']
    bogus = unit['study_url'].replace(
        f"/stage/{unit['stage_number']}/", '/stage/abc/')

    assert client.get(bogus,
                      query_string={'user_id': learner['user_id']}).status_code == 400


def test_missing_roadmap_is_404(client, learner):
    resp = client.get('/study/roadmap/does-not-exist',
                      query_string={'user_id': learner['user_id']})
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# 4. Shared evidence across the three centres
# ---------------------------------------------------------------------------

def test_study_evidence_is_visible_in_practice_and_quiz(client, learner):
    unit = learner['first']
    query = {'user_id': learner['user_id']}

    posted = client.post('/api/roadmap-learning/study/evidence', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'answered': 10,
        'correct': 9,
    }, query_string=query)
    assert posted.status_code == 200
    assert posted.get_json()['progress']['study_mastery_percentage'] == 90.0

    # The same unit, seen from Practice, now reports the Study evidence.
    progress = client.get('/api/roadmap-learning/unit', query_string={
        **query,
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
    }).get_json()['progress']

    assert progress['study_mastery_percentage'] == 90.0
    assert progress['study_questions_answered'] == 10


def test_practice_then_quiz_reaches_completion(client, learner):
    unit = learner['units'][0] if len(learner['units']) > 0 else learner['first']
    query = {'user_id': learner['user_id']}
    base = {
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
    }

    client.post('/api/roadmap-learning/study/evidence',
                json={**base, 'answered': 10, 'correct': 10}, query_string=query)
    client.post('/api/roadmap-learning/practice/submit',
                json={**base, 'attempts': 6, 'correct': 5, 'level': 3},
                query_string=query)
    result = client.post('/api/roadmap-learning/quiz/submit',
                         json={**base, 'accuracy': 90.0, 'level': 'Expert'},
                         query_string=query)

    assert result.status_code == 200
    progress = result.get_json()['progress']
    assert progress['state'] == 'completed'
    assert progress['study_mastery_percentage'] == 100.0
    assert progress['practice_accuracy'] >= 60.0
    assert progress['quiz_accuracy'] == 90.0
    assert progress['quiz_best_level'] == 'Expert'


# ---------------------------------------------------------------------------
# 5. A quiz is never resume evidence
# ---------------------------------------------------------------------------

def test_quiz_submit_reports_no_resume_evidence_written(client, learner):
    unit = learner['first']
    resp = client.post('/api/roadmap-learning/quiz/submit', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'accuracy': 100.0,
        'level': 'Expert',
    }, query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    body = resp.get_json()
    assert body['resumed_evidence_written'] is False
    assert 'accuracy' not in body['progress'], \
        'quiz score must not leak into any resume-facing measure'


def test_journey_api_reports_separate_measures(client, learner):
    resp = client.get('/api/roadmap-learning/journey', query_string={
        'roadmap_id': learner['roadmap_id'],
        'user_id': learner['user_id'],
    })

    assert resp.status_code == 200
    stages = resp.get_json()['stages']
    assert stages
    for stage in stages:
        for concept in stage['concepts']:
            assert {'concept_id', 'concept_name', 'status', 'unit_id',
                    'study_url', 'practice_url', 'quiz_url'} <= set(concept)


# ---------------------------------------------------------------------------
# 6. Malformed input is rejected, not stored
# ---------------------------------------------------------------------------

def test_counts_cannot_exceed_each_other(client, learner):
    unit = learner['first']
    resp = client.post('/api/roadmap-learning/study/evidence', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'answered': 4,
        'correct': 99,
    }, query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    progress = resp.get_json()['progress']
    assert progress['study_questions_correct'] <= progress['study_questions_answered']


def test_negative_counts_are_clamped(client, learner):
    unit = learner['first']
    resp = client.post('/api/roadmap-learning/practice/submit', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'attempts': -5,
        'correct': -9,
    }, query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    progress = resp.get_json()['progress']
    assert progress['practice_attempts'] >= 0
    assert progress['practice_correct'] >= 0


def test_quiz_accuracy_is_clamped(client, learner):
    unit = learner['first']
    resp = client.post('/api/roadmap-learning/quiz/submit', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'accuracy': 9999.0,
    }, query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    assert resp.get_json()['progress']['quiz_accuracy'] <= 100.0


def test_non_numeric_accuracy_does_not_crash(client, learner):
    unit = learner['first']
    resp = client.post('/api/roadmap-learning/quiz/submit', json={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'accuracy': 'not-a-number',
    }, query_string={'user_id': learner['user_id']})

    assert resp.status_code == 200
    assert resp.get_json()['progress']['quiz_accuracy'] == 0.0


def test_empty_payload_is_rejected(client, learner):
    resp = client.post('/api/roadmap-learning/study/evidence', json={},
                       query_string={'user_id': learner['user_id']})

    assert resp.status_code in (400, 404)


# ---------------------------------------------------------------------------
# API payload shape
# ---------------------------------------------------------------------------

def test_practice_set_api_returns_the_six_level_ladder(client, learner):
    unit = learner['first']
    resp = client.get('/api/roadmap-learning/practice-set', query_string={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'user_id': learner['user_id'],
    })

    assert resp.status_code == 200
    levels = resp.get_json()['levels']
    assert len(levels) == 6
    assert all(entry['prompt'] and entry['options'] for entry in levels)


def test_quiz_set_api_caps_questions_per_level(client, learner):
    unit = learner['first']
    resp = client.get('/api/roadmap-learning/quiz-set', query_string={
        'roadmap_id': learner['roadmap_id'],
        'stage': unit['stage_number'],
        'concept': unit['concept_id'],
        'per_level': 5000,
        'user_id': learner['user_id'],
    })

    assert resp.status_code == 200
    quiz = resp.get_json()['quiz']
    assert quiz['total_questions'] <= 100, 'per_level must stay capped at 20'


def test_next_step_api_names_the_concept(client, learner):
    resp = client.get('/api/roadmap-learning/next-step', query_string={
        'roadmap_id': learner['roadmap_id'],
        'user_id': learner['user_id'],
    })

    assert resp.status_code == 200
    body = resp.get_json()
    assert body['action']
    assert body['reason']
