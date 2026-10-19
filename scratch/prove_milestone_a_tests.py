"""Prove the Milestone A tests actually catch the three defects they cover.

Reintroduces each bug, runs the targeted test, and reports pass/fail.
Read-only with respect to application code: every defect is reverted at the end.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {
    'career_db.py': os.path.join(ROOT, 'database', 'career_db.py'),
    'service.py': os.path.join(ROOT, 'services', 'learning_progress', 'service.py'),
    'topic_registry.py': os.path.join(ROOT, 'services', 'career_track', 'topic_registry.py'),
}

# (label, file, buggy_snippet, fixed_snippet, test selector)
BUGS = [
    (
        'progress-loss on roadmap regeneration',
        'career_db.py',
        """        cursor.execute('DELETE FROM roadmap_items WHERE submission_id = ?', (roadmap.submission_id,))""",
        None,  # handled specially below
        'test_progress_survives_roadmap_regeneration',
    ),
    (
        'identity mismatch (progress keyed by submission_id)',
        'topic_registry.py',
        "    progress_user_id = user_id or submission_id or \"default_student\"",
        "    progress_user_id = submission_id or \"default_student\"",
        'test_user_a_cannot_see_user_b_progress',
    ),
    (
        'fake completion (stage completes without full evidence)',
        'service.py',
        "        if required and all(s == COMPLETED for s in topic_states):",
        "        if required and any(s != NOT_STARTED for s in topic_states):",
        'test_stage_completes_only_with_full_evidence',
    ),
    (
        'isolation bypass (cross-user roadmap readable)',
        'service.py',
        "    if submission_id and not submission_belongs_to_user(submission_id, user_id):",
        "    if False:",
        'test_user_a_cannot_read_user_b_roadmap',
    ),
]


def run(selector):
    proc = subprocess.run(
        [sys.executable, '-m', 'pytest',
         f'tests/test_shared_learning_progress.py::{selector}', '-q'],
        cwd=ROOT, capture_output=True, text=True)
    return proc.returncode, proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ''


def main():
    backups = {p: open(p, encoding='utf-8').read() for p in TARGETS.values()}
    try:
        print('=' * 72)
        print('PROOF: each test fails when its defect is reintroduced')
        print('=' * 72)
        for label, fname, buggy, fixed, selector in BUGS:
            path = TARGETS[fname]
            src = backups[path]
            if buggy not in src:
                print(f'  SKIP  {label}: snippet not found in {fname}')
                continue

            if fixed is None:
                # Restore the original delete-only behaviour.
                start = src.find('        # Preserve real progress across the rebuild')
                end = src.find("        conn.commit()", start)
                mutated = src[:start] + (
                    "        cursor.execute('DELETE FROM roadmap_items WHERE submission_id = ?',"
                    " (roadmap.submission_id,))\n"
                ) + src[end:]
            else:
                mutated = src.replace(buggy, fixed, 1)

            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(mutated)
            code, tail = run(selector)
            verdict = 'CAUGHT (test failed)' if code != 0 else 'NOT CAUGHT (!!)'
            print(f'  {verdict:22} {label}')
            print(f'      test: {selector}')
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(src)
    finally:
        for path, src in backups.items():
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(src)
        print()
        print('all source files restored')

    code, tail = run('TestSharedLearningProgress')
    print(f'post-restore suite result: exit={code} {tail}')


if __name__ == '__main__':
    main()
