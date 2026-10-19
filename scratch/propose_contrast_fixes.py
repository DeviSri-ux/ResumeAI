"""
Generate hue-preserving darkened text colours that reach WCAG AA (4.5:1)
against the composited background, for the contrast failures found by
learning_contrast_audit.py.

Read-only: prints proposed replacements. Apply deliberately after review.
"""
import os
import re
import colorsys

import learning_contrast_audit as audit

MIN_RATIO = 4.5
TARGET_RATIO = 5.2  # small margin above AA


def rgb_to_hex(rgb):
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(c)))) for c in rgb[:3])


def darken_until_ok(fg_hex, bg_rgb, target=TARGET_RATIO):
    """Darken fg_hex (preserving hue/saturation feel) until it passes on bg_rgb."""
    src = audit.to_rgba(fg_hex)
    if src is None:
        return None, None
    r, g, b = (c / 255.0 for c in src[:3])
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    for step in range(1, 101):
        lightness = l * (1 - step * 0.01)
        if lightness <= 0.02:
            break
        nr, ng, nb = colorsys.hls_to_rgb(h, lightness, s)
        cand = (round(nr * 255), round(ng * 255), round(nb * 255), 1.0)
        if audit.contrast(cand, bg_rgb) >= target:
            return rgb_to_hex(cand), round(audit.contrast(cand, bg_rgb), 2)
    return None, None


def main():
    proposals = []

    for name, line, bg_raw, colour, ratio in audit.inline_findings():
        path = _find_template(name, line, bg_raw, colour)
        if path is None:
            continue
        bg = audit.composite(audit.to_rgba(bg_raw), audit.CARD_SURFACE)
        new, new_ratio = darken_until_ok(colour, bg)
        if new:
            proposals.append((os.path.relpath(path, audit.ROOT), line, colour, new, ratio, new_ratio))

    for name, line, bg_raw, colour, ratio, sel in audit.css_findings():
        # Skip dark-surface false positives: white text on dark celebration card
        if sel.startswith('.btn-cel'):
            continue
        path = os.path.join(audit.ROOT, 'static', 'css', name)
        if 'study-step-item' in sel or 'study-trigger-btn' in sel:
            # dark translucent background on a white card -> lighten the surface
            proposals.append((os.path.relpath(path, audit.ROOT), line,
                              f'{sel} background/text', 'SURFACE-LIGHTEN', ratio, None))
            continue
        bg = audit.composite(audit.to_rgba(bg_raw), audit.CARD_SURFACE)
        new, new_ratio = darken_until_ok(colour, bg)
        if new:
            proposals.append((os.path.relpath(path, audit.ROOT), line,
                              f'{sel} {colour}', new, ratio, new_ratio))

    print(f'{"FILE":34} {"LINE":>5}  {"CURRENT":22} {"PROPOSED":10} {"OLD":>6} {"NEW":>6}')
    print('-' * 96)
    for f, line, cur, new, old, nw in proposals:
        print(f'{f:34} {line:>5}  {cur[:22]:22} {str(new)[:10]:10} {old:>6} {str(nw):>6}')


def _find_template(name, line, bg_raw, colour):
    for path in audit.TEMPLATES:
        if os.path.basename(path) != name:
            continue
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
        for m in re.finditer(r'style="([^"]*)"', src):
            if src[:m.start()].count('\n') + 1 != line:
                continue
            if bg_raw in m.group(1) and colour in m.group(1):
                return path
    return None


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
