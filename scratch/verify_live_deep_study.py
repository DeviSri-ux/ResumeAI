import urllib.request
import json

def verify_live():
    url = 'http://127.0.0.1:5000/study/roadmap/eec7a18a-0a67-4521-8876-e8282c16bf77/stage/1/concept/concept-01?user_id=usr_1de1c34042bf'
    req = urllib.request.urlopen(url)
    assert req.status == 200, f"Expected status 200, got {req.status}"
    html = req.read().decode('utf-8')

    checks = [
        ('Technical Learning Objectives', 'Technical Learning Objectives' in html),
        ('Key Technical Takeaways', 'Key Technical Takeaways' in html),
        ('Worked Examples', 'Progressive Worked Examples' in html),
        ('Debugging Section', 'Debugging' in html),
        ('Practical Assignment', 'Practical Engineering Assignment' in html),
        ('No raw dict leak (key_points)', "{&#39;key_points&#39;:" not in html),
        ('No raw dict leak (what_is_it)', "{&#39;what_is_it&#39;:" not in html),
        ('Checkmark badges present', '&#10003;' in html),
        ('Code blocks present', '<code>' in html),
        ('Mark Concept Understood Button', 'btnRecordStudy' in html),
    ]

    print("=== LIVE STUDY CONCEPT VERIFICATION ===")
    all_ok = True
    for label, passed in checks:
        print(f"{label:35} -> {'PASS' if passed else 'FAIL'}")
        if not passed:
            all_ok = False

    # Practice API check
    practice_url = 'http://127.0.0.1:5000/api/roadmap-learning/practice-set?roadmap_id=eec7a18a-0a67-4521-8876-e8282c16bf77&stage=1&concept=concept-01&user_id=usr_1de1c34042bf'
    p_res = json.loads(urllib.request.urlopen(practice_url).read().decode('utf-8'))
    print("\n=== LIVE PRACTICE API VERIFICATION ===")
    print(f"Practice Levels Count: {len(p_res.get('levels', []))}")
    assert len(p_res.get('levels', [])) == 6
    for q in p_res.get('levels', []):
        assert 'objective_id' in q
        assert 'objective_name' in q
    print("All 6 practice levels have objective_id and objective_name: PASS")

    # Quiz API check
    quiz_url = 'http://127.0.0.1:5000/api/roadmap-learning/quiz-set?roadmap_id=eec7a18a-0a67-4521-8876-e8282c16bf77&stage=1&concept=concept-01&user_id=usr_1de1c34042bf'
    q_res = json.loads(urllib.request.urlopen(quiz_url).read().decode('utf-8'))
    print("\n=== LIVE QUIZ API VERIFICATION ===")
    quiz_data = q_res.get('quiz', {})
    total_q = quiz_data.get('total_questions', 0)
    print(f"Total Quiz Questions: {total_q}")
    assert total_q == 100
    levels = quiz_data.get('levels', [])
    print(f"Quiz Levels Count: {len(levels)}")
    assert len(levels) == 5
    for lvl in levels:
        print(f"  Level '{lvl['level']}': {len(lvl['questions'])} questions")
        assert len(lvl['questions']) == 20
        for q in lvl['questions']:
            assert 'objective_id' in q
            assert 'objective_name' in q
    print("All 100 quiz questions across 5 levels have objective_id and objective_name: PASS")

    assert all_ok
    print("\nALL LIVE VERIFICATIONS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    verify_live()
