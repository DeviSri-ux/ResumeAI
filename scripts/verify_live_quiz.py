"""
Live HTTP Verification Script for ResumeAI Quiz Center (Milestone 4).
Verifies:
1. POST /api/quiz/session/start
2. GET  /api/quiz/session/<id>
3. POST /api/quiz/session/<id>/submit
4. POST /api/quiz/session/<id>/complete
5. GET  /quiz/result/<id>
6. GET  /quiz/history
"""

import urllib.request
import json
import sys

base_url = 'http://127.0.0.1:5000'

def run_checks():
    print("Testing live Quiz Center endpoints...")

    # 1. Start a live quiz session
    req = urllib.request.Request(
        f'{base_url}/api/quiz/session/start',
        data=json.dumps({'topic_id': 'quiz-python-oop', 'quiz_type': 'topic', 'difficulty': 'Adaptive', 'question_count': 3}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as resp:
        start_data = json.loads(resp.read().decode('utf-8'))
        assert start_data['success'] is True
        sess_id = start_data['session']['id']
        q_id = start_data['session']['question_ids'][0]
        print(f"  [PASS] Start Session: ID {sess_id}")

    # 2. Get session state (check answer concealment)
    with urllib.request.urlopen(f'{base_url}/api/quiz/session/{sess_id}') as resp:
        state_data = json.loads(resp.read().decode('utf-8'))
        assert state_data['success'] is True
        assert 'correct_answer' not in state_data['state']['current_question']
        print(f"  [PASS] Get Session State: Answer concealed successfully")

    # 3. Submit an answer
    req = urllib.request.Request(
        f'{base_url}/api/quiz/session/{sess_id}/submit',
        data=json.dumps({'question_id': q_id, 'user_answer': 'False', 'time_spent': 10}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as resp:
        sub_data = json.loads(resp.read().decode('utf-8'))
        assert sub_data['success'] is True
        print(f"  [PASS] Submit Answer: Correct={sub_data['is_correct']}, Feedback provided")

    # 4. Complete session
    req = urllib.request.Request(
        f'{base_url}/api/quiz/session/{sess_id}/complete',
        data=json.dumps({}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as resp:
        comp_data = json.loads(resp.read().decode('utf-8'))
        assert comp_data['success'] is True
        print(f"  [PASS] Complete Session: Score {comp_data['score']}/{comp_data['total_questions']}, Accuracy {comp_data['accuracy']}%")

    # 5. Check result view HTML
    with urllib.request.urlopen(f'{base_url}/quiz/result/{sess_id}') as resp:
        assert resp.status == 200
        html = resp.read().decode('utf-8')
        assert "Assessment Completed" in html
        print(f"  [PASS] Result HTML View: HTTP 200 ({len(html)} bytes)")

    # 6. Check history HTML
    with urllib.request.urlopen(f'{base_url}/quiz/history') as resp:
        assert resp.status == 200
        html = resp.read().decode('utf-8')
        assert "Historical Assessment Record" in html
        print(f"  [PASS] History HTML View: HTTP 200 ({len(html)} bytes)")

    print("\n[Result] All Live Quiz Center endpoints verified successfully!")

if __name__ == '__main__':
    run_checks()
