"""
Test Suite: Canonical roadmap learning hierarchy (services/roadmap_learning)

The personalized Career Roadmap is the single source of truth. These tests lock
in the properties that the three centers depend on:

1. The resolver returns EVERY required concept of EVERY stage (no silent drops).
2. Learning-unit identity is stable and shared by Study, Practice and Quiz.
3. Cross-learner isolation: nobody can read another learner's roadmap or progress.
4. Stage journey renders all seven stages with correct ✓ / ● / ○ symbols.
5. Progress is evidence-based: opening a page never completes anything, and the
   three channels keep separate measures.
6. Next-step guidance names the real blocking channel.
7. Practice provides a progressive 6-level ladder with distinct question types.
8. Quiz provides exactly 5 graded levels x 20 = 100 genuinely different questions.
9. Weak units only ever come from real attempted evidence.
10. Study content is built from the learner's own roadmap, not a generic catalog.
"""

import pytest

from services.roadmap_learning import (
    PRACTICE_LEVELS,
    QUIZ_LEVELS,
    attach_progress,
    build_study_content,
    classify_domain,
    generate_practice,
    generate_quiz,
    get_concept_context,
    get_first_incomplete_unit,
    get_learning_sequence,
    get_learning_unit,
    get_learning_units_from_roadmap,
    get_next_step,
    get_stage_journey,
    get_unit_progress,
    get_weak_units,
    record_unit_activity,
    resolve_user_for_roadmap,
)
from services.learning_progress.states import (
    COMPLETED,
    NOT_STARTED,
    PRACTICE_COMPLETION_ACCURACY,
    QUIZ_COMPLETION_ACCURACY,
    RETEST_REQUIRED,
    STUDY_COMPLETION_MASTERY,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def roadmap_env(monkeypatch):
    """A fake owned roadmap plus a second, unrelated learner.

    Using the real resolver with an injected roadmap keeps the tests focused on
    hierarchy behaviour instead of on how a roadmap happens to be generated.
    """
    from services.roadmap_learning import resolver

    class FakeStage:
        def __init__(self, stage_number, title, learn):
            self.id = f'stage-{stage_number}'
            self.stage_number = stage_number
            self.stage_title = title
            self.learn = learn
            self.what = f'Objective for stage {stage_number}'
            self.why = f'Rationale for stage {stage_number}'
            self.completion_condition = f'Done when stage {stage_number} is done'
            self.practice = [f'drill {n}' for n in range(2)]
            self.build = f'Build artefact {stage_number}'
            self.resume_action = f'Resume action {stage_number}'

    class FakeRoadmap:
        target_role = 'Full Stack Developer'

    stages = [
        FakeStage(1, 'Stage 1: Frontend Foundations',
                  ['Semantic HTML5 & modern CSS layouts', 'JavaScript DOM events']),
        FakeStage(2, 'Stage 2: Data Modelling',
                  ['Relational modelling', 'B-tree indexing', 'JOIN query planning']),
        FakeStage(3, 'Stage 3: Testing',
                  ['Integration testing with pytest']),
    ]
    # Stage 4 intentionally has no concepts: it must still appear in the journey.
    stages.append(FakeStage(4, 'Stage 4: Empty On Purpose', []))

    class FakeRoadmap:
        target_role = 'Full Stack Developer'
        stages = None  # assigned below, once `stages` is fully built

    roadmap = FakeRoadmap()
    roadmap.stages = stages

    monkeypatch.setattr('database.career_db.get_roadmap',
                        lambda rid: roadmap if rid == 'road-a' else None)
    # The resolver binds ownership at import time, so patch where it is used.
    monkeypatch.setattr(
        'services.roadmap_learning.resolver.submission_belongs_to_user',
        lambda rid, uid: rid == 'road-a' and uid in ('user-a',))

    return {
        'roadmap_id': 'road-a',
        'user_id': 'user-a',
        'other_user': 'user-b',
        'stages': stages,
    }


@pytest.fixture(autouse=True)
def isolated_progress(monkeypatch, tmp_path):
    """Run progress recording against a throwaway DB, never the real one.

    A file is used rather than ``:memory:`` because the service opens and closes
    its own connection per call; each call must see the same rows.
    """
    import sqlite3

    from services.roadmap_learning import progress as progress_module

    db_path = tmp_path / 'progress_test.sqlite'
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute('''CREATE TABLE learning_unit_progress (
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
    conn.commit()
    conn.close()

    def connect():
        connection = sqlite3.connect(str(db_path))
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(progress_module, 'get_db_connection', connect)
    return db_path


# ---------------------------------------------------------------------------
# 1. The resolver keeps every required concept
# ---------------------------------------------------------------------------

def test_resolver_returns_every_required_concept(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')

    assert len(units) == 6, 'all 6 required concepts across 3 populated stages'
    assert all(u['is_required'] for u in units)
    assert len({u['unit_id'] for u in units}) == 6, 'unit ids must be unique'
    assert len({u['concept_name'] for u in units}) == 6


def test_concepts_are_in_roadmap_order(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')

    assert [u['sequence_order'] for u in units] == [1, 2, 3, 4, 5, 6]
    assert units[0]['concept_name'] == 'Semantic HTML5 & modern CSS layouts'
    assert units[2]['concept_name'] == 'Relational modelling', 'stage 2 concept 1'
    assert units[2]['stage_number'] == 2
    assert units[5]['concept_name'] == 'Integration testing with pytest'


def test_concept_ids_are_stable_and_repeatable(roadmap_env):
    first = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    second = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')

    assert [u['unit_id'] for u in first] == [u['unit_id'] for u in second]
    assert first[0]['concept_id'] == 'concept-01'
    assert first[2]['concept_id'] == 'concept-01', 'ids repeat per stage'
    assert first[2]['unit_id'] != first[0]['unit_id'], 'but units stay distinct'


def test_unit_carries_roadmap_context(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]

    assert unit['stage_title'] == 'Frontend Foundations', 'prefix stripped'
    assert unit['target_role'] == 'Full Stack Developer'
    assert unit['stage_objective'] and unit['stage_why']
    assert unit['stage_completion_condition'] and unit['stage_resume_action']


def test_unknown_roadmap_yields_nothing(roadmap_env):
    assert get_learning_units_from_roadmap(roadmap_env['user_id'], 'nope') == []


# ---------------------------------------------------------------------------
# 2. One identity across Study, Practice and Quiz
# ---------------------------------------------------------------------------

def test_all_three_centers_share_one_identity(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]

    for url in (unit['study_url'], unit['practice_url'], unit['quiz_url']):
        assert '/road-a/stage/1/concept/concept-01' in url
    assert unit['study_url'].startswith('/study/')
    assert unit['practice_url'].startswith('/practice/')
    assert unit['quiz_url'].startswith('/quiz/')
    assert unit['unit_id'] == 'stage-1::concept-01'


def test_get_learning_unit_resolves_exactly_one(roadmap_env):
    unit = get_learning_unit(roadmap_env['user_id'], 'road-a', 2, 'concept-02')

    assert unit is not None
    assert unit['concept_name'] == 'B-tree indexing'
    assert unit['unit_id'] == 'stage-2::concept-02'


def test_get_learning_unit_rejects_wrong_stage_or_concept(roadmap_env):
    assert get_learning_unit(roadmap_env['user_id'], 'road-a', 2, 'concept-09') is None
    assert get_learning_unit(roadmap_env['user_id'], 'road-a', 99, 'concept-01') is None


# ---------------------------------------------------------------------------
# 3. Isolation
# ---------------------------------------------------------------------------

def test_other_learner_cannot_read_this_roadmap(roadmap_env):
    assert resolve_user_for_roadmap('road-a', 'user-b') is None
    assert get_learning_units_from_roadmap('user-b', 'road-a') == []
    assert get_stage_journey('user-b', 'road-a') == []
    assert get_learning_unit('user-b', 'road-a', 1, 'concept-01') is None


def test_missing_identity_resolves_to_nothing(roadmap_env):
    assert resolve_user_for_roadmap('road-a', None) is None
    assert resolve_user_for_roadmap(None, 'user-a') is None
    assert get_learning_units_from_roadmap(None, 'road-a') == []


def test_progress_is_not_shared_between_learners(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         study_answered=10, study_correct=10)

    mine = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')
    theirs = get_unit_progress('user-b', unit['unit_id'], 'road-a')

    assert mine['state'] != NOT_STARTED
    assert theirs['state'] == NOT_STARTED
    assert theirs['has_evidence'] is False


# ---------------------------------------------------------------------------
# 4. Stage journey
# ---------------------------------------------------------------------------

def test_stage_journey_lists_every_stage_including_empty_ones(roadmap_env):
    journey = get_stage_journey(roadmap_env['user_id'], 'road-a')

    assert [s['stage_number'] for s in journey] == [1, 2, 3, 4]
    assert journey[-1]['total_concepts'] == 0
    assert journey[-1]['symbol'] == '○', 'an empty stage is never marked complete'


def test_stage_journey_symbols_track_real_evidence(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')

    # Nothing attempted: every stage is upcoming.
    journey = get_stage_journey(roadmap_env['user_id'], 'road-a')
    assert all(s['status'] == 'not_started' for s in journey)

    # Complete every concept of stage 1.
    for unit in [u for u in units if u['stage_number'] == 1]:
        record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                             study_answered=20, study_correct=20,
                             practice_attempts=10, practice_correct=10,
                             practice_level=4, quiz_attempted=True,
                             quiz_accuracy=90.0, quiz_level='Expert')

    journey = get_stage_journey(roadmap_env['user_id'], 'road-a')
    assert journey[0]['status'] == 'completed'
    assert journey[0]['symbol'] == '✓'
    assert journey[0]['completed_concepts'] == journey[0]['total_concepts'] == 2
    assert journey[1]['symbol'] == '○'


# ---------------------------------------------------------------------------
# 5. Progress is evidence-based, and channels stay separate
# ---------------------------------------------------------------------------

def test_opening_a_unit_never_completes_it(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['state'] == NOT_STARTED
    assert progress['status'] == 'not_started'
    assert progress['has_evidence'] is False
    assert progress['study_mastery_percentage'] == 0.0


def test_channels_keep_separate_measures(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         study_answered=10, study_correct=10,
                         practice_attempts=5, practice_correct=2)

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['study_mastery_percentage'] == 100.0
    assert progress['practice_accuracy'] == 40.0
    assert progress['quiz_accuracy'] == 0.0, 'quiz never borrows practice results'
    assert progress['quiz_attempts'] == 0
    assert 'overall_score' not in progress, 'no invented combined score'


def test_study_mastery_is_cumulative(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         study_answered=6, study_correct=4)
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         study_answered=10, study_correct=10)

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['study_questions_answered'] == 16
    assert progress['study_questions_correct'] == 14
    assert progress['study_mastery_percentage'] == 87.5


def test_practice_accuracy_is_correct_over_attempts(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         practice_attempts=8, practice_correct=7)

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['practice_attempts'] == 8
    assert progress['practice_accuracy'] == 87.5


def test_best_results_are_kept_and_attempts_counted(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         quiz_attempted=True, quiz_accuracy=85.0,
                         quiz_level='Advanced')
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         quiz_attempted=True, quiz_accuracy=30.0,
                         quiz_level='Easy')

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['quiz_attempts'] == 2, 'both attempts are recorded'
    assert progress['quiz_accuracy'] == 85.0, 'best accuracy is kept'
    assert progress['quiz_best_level'] == 'Advanced', 'highest level is kept'


def test_completion_requires_all_three_channels(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]

    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         study_answered=10, study_correct=10)
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         practice_attempts=5, practice_correct=5)
    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')
    assert progress['state'] != COMPLETED, 'study + practice is not enough'

    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         quiz_attempted=True, quiz_accuracy=90.0)
    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')
    assert progress['state'] == COMPLETED


def test_zero_percent_quiz_counts_as_a_failure(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a',
                         study_answered=10, study_correct=10,
                         practice_attempts=5, practice_correct=5,
                         quiz_attempted=True, quiz_accuracy=0.0)

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['state'] == RETEST_REQUIRED
    assert progress['status'] == 'in_progress', 'a failure is still real progress'


def test_activity_without_evidence_leaves_state_untouched(roadmap_env):
    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    record_unit_activity(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    progress = get_unit_progress(roadmap_env['user_id'], unit['unit_id'], 'road-a')

    assert progress['state'] == NOT_STARTED
    assert progress['has_evidence'] is False


def test_record_activity_requires_full_identity():
    with pytest.raises(ValueError):
        record_unit_activity('', 'unit', 'road-a')
    with pytest.raises(ValueError):
        record_unit_activity('user', '', 'road-a')
    with pytest.raises(ValueError):
        record_unit_activity('user', 'unit', '')


def test_attach_progress_overlays_real_state(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    record_unit_activity(roadmap_env['user_id'], units[0]['unit_id'], 'road-a',
                         study_answered=10, study_correct=10)

    attached = attach_progress(roadmap_env['user_id'], units)

    assert attached[0]['status'] != 'not_started'
    assert attached[1]['status'] == 'not_started'


# ---------------------------------------------------------------------------
# 6. Next-step guidance
# ---------------------------------------------------------------------------

def test_next_step_starts_study_for_a_untouched_roadmap(roadmap_env):
    step = get_next_step(roadmap_env['user_id'], 'road-a')

    assert step['action'] == 'start_study'
    assert step['unit']['concept_name'] == 'Semantic HTML5 & modern CSS layouts'


def test_next_step_names_the_real_blocking_channel(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    first = units[0]
    record_unit_activity(roadmap_env['user_id'], first['unit_id'], 'road-a',
                         study_answered=10, study_correct=10,
                         practice_attempts=5, practice_correct=1,
                         quiz_attempted=True, quiz_accuracy=85.0)

    step = get_next_step(roadmap_env['user_id'], 'road-a')
    assert step['action'] == 'targeted_practice'
    assert str(PRACTICE_COMPLETION_ACCURACY) in step['reason']


def test_next_step_asks_for_retest_after_passing_quiz(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    first = units[0]
    record_unit_activity(roadmap_env['user_id'], first['unit_id'], 'road-a',
                         study_answered=10, study_correct=10)
    record_unit_activity(roadmap_env['user_id'], first['unit_id'], 'road-a',
                         practice_attempts=5, practice_correct=5)
    record_unit_activity(roadmap_env['user_id'], first['unit_id'], 'road-a',
                         quiz_attempted=True, quiz_accuracy=40.0)

    step = get_next_step(roadmap_env['user_id'], 'road-a')
    assert step['action'] == 'review_then_retest'


def test_next_step_without_a_roadmap_is_explicit():
    assert get_next_step('user-a', 'missing')['action'] == 'none'


# ---------------------------------------------------------------------------
# 7. Weak units
# ---------------------------------------------------------------------------

def test_weak_units_only_come_from_real_attempts(roadmap_env):
    assert get_weak_units(roadmap_env['user_id'], 'road-a') == [], \
        'never attempted means never "weak"'

    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    record_unit_activity(roadmap_env['user_id'], units[0]['unit_id'], 'road-a',
                         study_answered=10, study_correct=4)

    weak = get_weak_units(roadmap_env['user_id'], 'road-a')
    assert len(weak) == 1
    assert weak[0]['concept_name'] == 'Semantic HTML5 & modern CSS layouts'
    assert weak[0]['weak_reason'], 'a real reason, not a vague label'
    assert 'Not assessed by a quiz yet.' in weak[0]['weak_reason']


def test_completed_units_are_not_weak(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    record_unit_activity(roadmap_env['user_id'], units[0]['unit_id'], 'road-a',
                         study_answered=10, study_correct=10,
                         practice_attempts=5, practice_correct=5,
                         quiz_attempted=True, quiz_accuracy=90.0)

    assert get_weak_units(roadmap_env['user_id'], 'road-a') == []


def test_first_incomplete_unit_skips_completed_ones(roadmap_env):
    units = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')
    record_unit_activity(roadmap_env['user_id'], units[0]['unit_id'], 'road-a',
                         study_answered=10, study_correct=10,
                         practice_attempts=5, practice_correct=5,
                         quiz_attempted=True, quiz_accuracy=90.0)

    nxt = get_first_incomplete_unit(roadmap_env['user_id'], 'road-a')
    assert nxt['concept_name'] == 'JavaScript DOM events'


# ---------------------------------------------------------------------------
# 8. Practice ladder
# ---------------------------------------------------------------------------

def test_practice_ladder_is_progressive_and_six_levels():
    assert len(PRACTICE_LEVELS) == 6
    assert [lvl['level'] for lvl in PRACTICE_LEVELS] == [1, 2, 3, 4, 5, 6]
    assert PRACTICE_LEVELS[0]['name'] == 'Foundation'
    assert PRACTICE_LEVELS[-1]['name'] == 'Challenging / Real-world'


def test_practice_produces_one_set_per_level_with_feedback():
    practice = generate_practice('B-tree indexing',
                                 'Data Modelling, Relational Databases & SQL',
                                 'concept-03')

    assert len(practice) == len(PRACTICE_LEVELS) == 6
    for entry, spec in zip(practice, PRACTICE_LEVELS):
        assert entry['level'] == spec['level']
        assert entry['question_type'], 'each level has a deliberate question type'
        assert entry['prompt']
        assert len(entry['options']) >= 3
        assert 0 <= entry['correct_index'] < len(entry['options'])
        assert entry['explanation']
        # Supportive wrong-answer experience, per the learning standard.
        for key in ('headline', 'why_not', 'concept', 'avoid', 'next'):
            assert entry['wrong_answer_feedback'][key], f'missing {key}'


def test_practice_questions_differ_across_levels():
    practice = generate_practice('JOIN query planning', 'SQL', 'concept-02')
    prompts = [entry['prompt'] for entry in practice]

    assert len(set(prompts)) == len(prompts)


# ---------------------------------------------------------------------------
# 9. Quiz bank
# ---------------------------------------------------------------------------

def test_quiz_levels_are_exactly_the_five_difficulty_ladders():
    assert QUIZ_LEVELS == ['Easy', 'Intermediate', 'Hard', 'Advanced', 'Expert']


def test_quiz_has_one_hundred_genuinely_different_questions():
    quiz = generate_quiz('B-tree indexing', 'Data Modelling', 'concept-03',
                         per_level=20)

    assert len(quiz['levels']) == 5
    assert quiz['total_questions'] == 100
    assert [lvl['level'] for lvl in quiz['levels']] == QUIZ_LEVELS

    questions = [q for lvl in quiz['levels'] for q in lvl['questions']]
    assert len(questions) == 100
    assert len({q['question_id'] for q in questions}) == 100
    assert len({q['prompt'] for q in questions}) == 100, \
        'a question bank must not be the same question reworded'


def test_every_question_is_well_formed_and_answerable():
    for concept in ['Semantic HTML5 & modern CSS layouts',
                    'System architecture design',
                    'Percentage and profit loss',
                    'Docker image builds']:
        quiz = generate_quiz(concept, 'Stage 1', 'c1', per_level=20)
        for lvl in quiz['levels']:
            for q in lvl['questions']:
                assert len(q['options']) >= 3
                assert 0 <= q['correct_index'] < len(q['options'])
                assert q['explanation']
                assert q['question_type']
                assert len(q['options']) == len(set(q['options'])), \
                    'duplicate options would make a question ambiguous'


def test_correct_answer_position_is_not_always_the_same():
    quiz = generate_quiz('B-tree indexing', 'Data Modelling', 'c1', per_level=20)
    positions = {q['correct_index']
                 for lvl in quiz['levels'] for q in lvl['questions']}

    assert len(positions) > 1, 'a predictable answer slot is guessable'


def test_quiz_covers_programming_and_non_programming_domains():
    assert classify_domain('React components', 'Frontend') == 'programming'
    assert classify_domain('B-tree indexing', 'SQL') == 'sql'
    assert classify_domain('Profit and loss', 'Quant') == 'aptitude'
    assert classify_domain('English grammar', 'Aptitude') == 'english'

    for concept in ['React components', 'Profit and loss', 'English grammar']:
        quiz = generate_quiz(concept, 'Stage 1', 'c1', per_level=20)
        assert quiz['total_questions'] == 100
        assert all(q['question_type']
                   for lvl in quiz['levels'] for q in lvl['questions'])


# ---------------------------------------------------------------------------
# 10. Study content comes from this learner's roadmap
# ---------------------------------------------------------------------------

def test_study_content_is_grounded_in_the_roadmap(roadmap_env, monkeypatch):
    monkeypatch.setattr('database.career_db.get_career_profile', lambda rid: None)
    monkeypatch.setattr('database.career_db.get_skill_gaps', lambda rid: [])

    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    content = build_study_content(unit, get_concept_context(unit))

    assert content['concept_name'] == 'Semantic HTML5 & modern CSS layouts'
    assert content['stage_number'] == 1
    assert content['target_role'] == 'Full Stack Developer'
    # Real teaching material, not a stub.
    assert content['foundation'] and content['understanding']
    assert content['examples'] and content['application']
    assert content['mistakes'], 'common mistakes are part of the study standard'
    assert content['career'] and content['final']


def test_concept_context_uses_the_learners_own_skill_gap(roadmap_env, monkeypatch):
    class FakeProfile:
        summary = 'Targeting full stack roles.'

    class FakeGap:
        skill_name = 'CSS Layouts'
        what_to_learn = 'Grid and flexbox for modern CSS layouts'
        priority_tier = 'HIGH'
        resume_evidence = 'Built a responsive dashboard'
        why_it_matters = 'Every frontend screen depends on this.'

    monkeypatch.setattr('database.career_db.get_career_profile',
                        lambda rid: FakeProfile())
    monkeypatch.setattr('database.career_db.get_skill_gaps',
                        lambda rid: [FakeGap()])

    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    context = get_concept_context(unit)

    assert context['target_job'] == 'Full Stack Developer'
    assert context['skill_gap'] == 'CSS Layouts'
    assert context['priority_tier'] == 'HIGH'
    assert context['current_evidence'] == 'Built a responsive dashboard'
    assert context['why_required'] == 'Every frontend screen depends on this.'


def test_concept_context_never_invents_a_gap(roadmap_env, monkeypatch):
    monkeypatch.setattr('database.career_db.get_career_profile', lambda rid: None)
    monkeypatch.setattr('database.career_db.get_skill_gaps', lambda rid: [])

    unit = get_learning_units_from_roadmap(roadmap_env['user_id'], 'road-a')[0]
    context = get_concept_context(unit)

    assert context['skill_gap'] is None
    assert context['priority_tier'] is None
    assert context['why_required'], 'falls back to the real stage rationale'
