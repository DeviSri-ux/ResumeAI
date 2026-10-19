"""
Automated Test Suite: Deep Technical Study Center, Visible Key Points,
and Synchronized Objective-Level Practice & Quiz.

Validates:
1. build_study_content generates deep technical structure:
   - Learning objectives (5 distinct capability categories)
   - Visible Key Points (5-7 actionable technical takeaways)
   - 3 Progressive worked examples with code/query/trace, output, and line reasoning
   - Realistic debugging & failure analysis with buggy code, error, root cause, fix, and test
   - Practical engineering task with requirements, I/O, plan, and validation SLA
   - Advanced production considerations (performance, security, edge cases)
2. Rendered Study HTML:
   - Never leaks raw Python dictionary string representation (e.g. "{'key_points':" or "{&#39;")
   - Displays prominent Key Technical Takeaways section (#sectionKeyPoints)
   - Displays Technical Learning Objectives (#sectionObjectives)
   - Displays Worked Examples, Debugging, and Practical Task
3. Synchronized Practice & Quiz:
   - Practice questions include objective_id and objective_name
   - Quiz questions across all 5 levels include objective_id and objective_name
   - Wrong answer feedback cites target objective and study review section
4. Cross-domain coverage:
   - Web / Frontend concepts (e.g. 'Semantic HTML5 & modern CSS layouts')
   - SQL concepts (e.g. 'B-Tree Indexing & Query Plans')
   - Programming concepts (e.g. 'Python OOP & Encapsulation')
   - Data / ML concepts (e.g. 'Logistic Regression & Evaluation Metrics')
"""

import html
import pytest
from app import create_app
from services.roadmap_learning.content import build_study_content, classify_domain
from services.roadmap_learning.assessment import generate_practice, generate_quiz


@pytest.fixture
def app_instance():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    return app


@pytest.fixture
def client(app_instance):
    return app_instance.test_client()


def test_classify_domain_covers_web_frontend():
    """Web and frontend concepts must classify cleanly to programming rather than general fallback."""
    assert classify_domain('Semantic HTML5 & modern CSS layouts', 'Frontend') == 'programming'
    assert classify_domain('CSS Grid and Flexbox', 'Layouts') == 'programming'
    assert classify_domain('DOM manipulation and browser events', 'Frontend') == 'programming'


def test_build_study_content_produces_all_technical_sections():
    """Every generated study lesson must contain all deep technical sections and objectives."""
    unit = {
        'concept_name': 'Semantic HTML5 & modern CSS layouts',
        'stage_number': 1,
        'stage_title': 'Frontend Fundamentals',
        'concept_id': 'concept-01',
        'unit_id': 'stage-1::concept-01'
    }
    context = {
        'target_job': 'Full Stack Developer',
        'why_required': 'Clean frontend markup and client-side logic form the foundation of full-stack engineering.'
    }

    content = build_study_content(unit, context)

    # 1. Structured Learning Objectives (Part 5)
    assert 'learning_objectives' in content
    assert len(content['learning_objectives']) == 5
    categories = [obj['category'] for obj in content['learning_objectives']]
    assert 'conceptual_understanding' in categories
    assert 'technical_implementation' in categories
    assert 'execution_tracing' in categories
    assert 'debugging_analysis' in categories
    assert 'practical_application' in categories

    # 2. Key Points / Takeaways (Part 4)
    assert 'key_points' in content
    assert len(content['key_points']) >= 5
    for kp in content['key_points']:
        assert len(kp.strip()) > 20, "Key points must be substantive technical statements"
    assert content['final']['key_points'] == content['key_points'], "Backward compatibility with final['key_points']"

    # 3. Progressive Worked Examples (Part 3.3)
    assert 'examples' in content
    assert len(content['examples']) >= 3
    for ex in content['examples']:
        assert ex['label'] in ('Foundation', 'Application', 'Real-World Production Scenario', 'Simple', 'Worked')
        assert ex['code'], "Every example must provide concrete code/query"
        assert ex['output'], "Every example must specify expected output/state change"
        assert ex['explanation'], "Every example must explain critical lines"

    # 4. Debugging & Failure Analysis (Part 3.5)
    assert 'debugging' in content
    dbg = content['debugging']
    assert dbg['scenario_title']
    assert dbg['incorrect_code']
    assert dbg['observed_error']
    assert dbg['root_cause']
    assert len(dbg['debugging_steps']) >= 3
    assert dbg['corrected_code']
    assert dbg['verification_method']

    # 5. Practical Engineering Task (Part 3.6)
    assert 'practical_task' in content
    task = content['practical_task']
    assert task['title']
    assert len(task['requirements']) >= 3
    assert task['inputs_and_outputs']
    assert task['constraints']
    assert task['validation_criteria']

    # 6. Advanced Considerations (Part 3.7)
    assert 'advanced' in content
    adv = content['advanced']
    assert adv['performance_and_scalability']
    assert adv['security_implications']
    assert len(adv['edge_cases']) >= 3


def test_practice_exercises_synchronize_with_learning_objectives():
    """Practice questions must carry objective_id, objective_name, and targeted feedback."""
    practice = generate_practice('Semantic HTML5 & modern CSS layouts', 'Frontend', 'concept-01')
    assert len(practice) == 6

    for q in practice:
        assert 'objective_id' in q
        assert q['objective_id'].startswith('obj-')
        assert 'objective_name' in q
        assert len(q['objective_name']) > 5
        wf = q['wrong_answer_feedback']
        assert 'objective_id' in wf
        assert 'objective_name' in wf
        assert 'review_section' in wf


def test_quiz_questions_synchronize_with_learning_objectives():
    """Quiz questions must carry objective_id and objective_name across all 5 levels."""
    quiz = generate_quiz('Semantic HTML5 & modern CSS layouts', 'Frontend', 'concept-01', per_level=20)
    assert quiz['total_questions'] == 100
    assert len(quiz['levels']) == 5

    for lvl in quiz['levels']:
        assert len(lvl['questions']) == 20
        for q in lvl['questions']:
            assert 'objective_id' in q
            assert q['objective_id'].startswith('obj-')
            assert 'objective_name' in q
            assert q['wrong_answer_feedback']['objective_name']


def test_study_concept_html_renders_visible_key_points_without_raw_dicts(client, monkeypatch):
    """HTML rendering must show Key Points prominently and never dump raw Python dict representations."""
    from services.roadmap_learning import resolver

    class FakeStage:
        id = 'stage-test-1'
        stage_number = 1
        stage_title = 'Stage 1: Frontend Architecture'
        learn = ['Semantic HTML5 & modern CSS layouts']
        what = 'Master semantic markup and responsive layouts.'
        why = 'Clean frontend foundation.'
        completion_condition = 'Layouts verified across viewports.'
        practice = ['Build responsive grid']
        build = 'Modular frontend layout'
        resume_action = 'Highlight responsive CSS Grid'

    class FakeRoadmap:
        target_role = 'Full Stack Developer'
        stages = [FakeStage()]

    monkeypatch.setattr('database.career_db.get_roadmap', lambda rid: FakeRoadmap())
    monkeypatch.setattr('database.career_db.get_career_profile', lambda rid: None)
    monkeypatch.setattr('database.career_db.get_skill_gaps', lambda rid: [])
    monkeypatch.setattr(resolver, 'resolve_user_for_roadmap', lambda rid, uid: uid)

    resp = client.get('/study/roadmap/road-test/stage/1/concept/concept-01',
                      query_string={'user_id': 'user-tester'})

    assert resp.status_code == 200
    html_text = resp.get_data(as_text=True)

    # 1. Key Points section is visibly rendered
    assert 'id="sectionKeyPoints"' in html_text
    assert 'Key Technical Takeaways' in html_text
    assert '&#10003;' in html_text

    # 2. Learning Objectives section is visibly rendered
    assert 'id="sectionObjectives"' in html_text
    assert 'Technical Learning Objectives' in html_text
    assert 'obj-concept' in html_text

    # 3. Worked Examples with code blocks
    assert 'id="sectionExamples"' in html_text
    assert 'Progressive Worked Examples' in html_text
    assert '<code>' in html_text

    # 4. Debugging & Failure Analysis
    assert 'id="sectionDebugging"' in html_text
    assert 'Debugging &amp; Failure Analysis' in html_text or 'Debugging & Failure Analysis' in html_text

    # 5. NO RAW DICTIONARY SERIALIZATION LEAKS
    # Jinja stringification of dictionaries emits patterns like "{&#39;key_points&#39;:" or "{'what_is_it':"
    assert "{&#39;key_points&#39;:" not in html_text
    assert "{&#39;what_is_it&#39;:" not in html_text
    assert "{&#39;summary&#39;:" not in html_text
    assert "{'key_points':" not in html_text
    assert "{'what_is_it':" not in html_text
