"""
Apply audited contrast fixes (spec 45-47) to Study / Practice / Quiz / Roadmap.

Only `color` (and two light-surface) values change. Backgrounds, layout,
brand hues and the approved light workspace are preserved.

Each replacement is asserted, so a drifted template fails loudly.
"""
import os
import re

import learning_contrast_audit as audit

ROOT = audit.ROOT

# (relative path, 1-based line, old hex, new hex)
INLINE_FIXES = [
    ('templates/study/hub.html', 15, '#7B4DFF', '#5B21B6'),
    ('templates/study/hub.html', 28, '#16B878', '#15803D'),
    ('templates/study/hub.html', 91, '#168CFF', '#075985'),
    ('templates/study/hub.html', 100, '#16B878', '#15803D'),
    ('templates/study/hub.html', 144, '#7B4DFF', '#5B21B6'),
    ('templates/study/hub.html', 165, '#7B4DFF', '#5B21B6'),
    ('templates/study/not_found.html', 13, '#C084FC', '#6B21A8'),
    ('templates/study/topic.html', 427, '#0284C7', '#075985'),
    ('templates/practice/hub.html', 196, '#EA580C', '#9A3412'),
    ('templates/practice/hub.html', 213, '#0284C7', '#075985'),
    ('templates/practice/session.html', 166, '#6ee7b7', '#065F46'),
    ('templates/roadmap.html', 45, '#16B878', '#15803D'),
    ('templates/roadmap.html', 50, '#168CFF', '#075985'),
    ('templates/roadmap.html', 202, '#7B4DFF', '#5B21B6'),
    ('templates/roadmap.html', 205, '#EA580C', '#9A3412'),
    ('templates/roadmap.html', 208, '#DB2777', '#9D174D'),
]

# (relative path, selector, old declaration line content, new declaration line content)
CSS_FIXES = [
    ('static/css/study.css', '.study-hero-tag',
     '    color: #DCE7FF;', '    color: #5B21B6;'),
    ('static/css/study.css', '.study-cat-pill:hover,',
     '    color: #ffffff;', '    color: #075985;'),
    ('static/css/practice.css', '.practice-tag',
     '    color: #FFE0B2;', '    color: #9A3412;'),
    ('static/css/practice.css', '.stat-icon-clock',
     '    color: #60A5FA;', '    color: #1D4ED8;'),
    ('static/css/practice.css', '.stat-icon-star',
     '    color: #C084FC;', '    color: #7E22CE;'),
    ('static/css/practice.css', '.revision-badge',
     '    color: #EA580C;', '    color: #9A3412;'),
    ('static/css/quiz.css', '.quiz-tag',
     '    color: #FCE7F3;', '    color: #9D174D;'),
    ('static/css/quiz.css', '.domain-pill:hover,',
     '    color: #fff;', '    color: #6B21A8;'),
]

# Dark translucent surfaces that actually sit on white cards.
SURFACE_FIXES = [
    ('static/css/study.css', '.study-trigger-btn',
     '    background: rgba(30, 41, 59, 0.6);',
     '    background: #F1F5F9;\n    color: #163A5F;'),
    ('static/css/study.css', '.study-step-item',
     '    background: rgba(30, 41, 59, 0.5);',
     '    background: #F8FAFC;\n    color: #294765;'),
]


def apply_block(path_rel, anchor, old, new):
    """Replace `old` with `new` only inside the CSS rule opened by `anchor`.

    Handles multi-line selector lists (".a:hover,\\n.b {"). Idempotent: a
    rule already carrying the new value is reported as skipped.
    """
    path = os.path.join(ROOT, path_rel)
    with open(path, encoding='utf-8') as fh:
        src = fh.read()

    selector = anchor.strip().rstrip(',')
    idx = src.find(selector)
    if idx == -1:
        raise AssertionError(f'anchor not found: {anchor} in {path_rel}')

    brace = src.find('{', idx)
    if brace == -1:
        raise AssertionError(f'no rule body for {anchor} in {path_rel}')
    end = src.find('}', brace)
    block = src[brace:end]

    if new.strip() in block:
        print(f'  already applied, skipping: {path_rel} {anchor}')
        return False
    if old not in block:
        raise AssertionError(f'{old.strip()!r} not inside {anchor} in {path_rel}')

    src = src[:brace] + block.replace(old, new, 1) + src[end:]
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(src)
    return True


def apply_inline():
    """Rewrite one colour per line, bottom-up so earlier line numbers stay valid."""
    by_file = {}
    for rel, line, old, new in INLINE_FIXES:
        by_file.setdefault(rel, []).append((line, old, new))

    applied = 0
    for rel, items in by_file.items():
        path = os.path.join(ROOT, rel)
        with open(path, encoding='utf-8') as fh:
            lines = fh.read().split('\n')
        for line_no, old, new in sorted(items, reverse=True):
            idx = line_no - 1
            target = lines[idx]
            if old.lower() not in target.lower():
                if new.lower() in target.lower():
                    continue  # already applied
                raise AssertionError(
                    f'{old} not on {rel}:{line_no} -> {target.strip()[:90]}')
            if 'color:' not in target:
                raise AssertionError(f'no color: on {rel}:{line_no}')
            lines[idx] = re.sub(re.escape(old), new, target, count=1,
                                flags=re.IGNORECASE)
            applied += 1
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(lines))
    return applied


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    n = apply_inline()
    print(f'inline colour replacements applied: {n}')

    for rel, anchor, old, new in CSS_FIXES:
        apply_block(rel, anchor, old, new)
        print(f'css colour fixed: {rel} {anchor}')

    for rel, anchor, old, new in SURFACE_FIXES:
        apply_block(rel, anchor, old, new)
        print(f'css surface fixed: {rel} {anchor}')
