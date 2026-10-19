"""
Contrast audit for the Study / Practice / Quiz / Roadmap learning pages (spec 45-47).

Flags text colours that fail WCAG AA (4.5:1 for body text, 3:1 for large text)
against the nearest declared background in the same inline style or CSS rule.

Read-only. Does not modify application code.
"""
import glob
import re
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TEMPLATES = (
    glob.glob(os.path.join(ROOT, 'templates', 'study', '*.html'))
    + glob.glob(os.path.join(ROOT, 'templates', 'practice', '*.html'))
    + glob.glob(os.path.join(ROOT, 'templates', 'quiz', '*.html'))
    + glob.glob(os.path.join(ROOT, 'templates', 'roadmap.html'))
)

CSS_FILES = [
    os.path.join(ROOT, 'static', 'css', n)
    for n in ('study.css', 'practice.css', 'quiz.css')
]

NAMED = {
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'navy': (7, 27, 58),
    'transparent': None,
    'inherit': None,
    'none': None,
}


def to_rgba(value):
    """Return (r,g,b,a) 0-255 / 0-1 for a hex, rgb()/rgba() or basic name."""
    if not value:
        return None
    value = value.strip().lower()
    if value in NAMED:
        rgb = NAMED[value]
        return None if rgb is None else (rgb[0], rgb[1], rgb[2], 1.0)
    if value.startswith('#'):
        h = value[1:]
        if len(h) == 3:
            h = ''.join(ch * 2 for ch in h)
        if len(h) == 8:
            h = h[:6]
        if len(h) != 6:
            return None
        try:
            r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            return None
        return (r, g, b, 1.0)
    if value.startswith('rgb'):
        nums = re.findall(r'[\d.]+', value)
        if len(nums) < 3:
            return None
        try:
            r, g, b = (int(float(n)) for n in nums[:3])
        except ValueError:
            return None
        a = float(nums[3]) if len(nums) > 3 else 1.0
        return (r, g, b, max(0.0, min(1.0, a)))
    return None


def composite(fg, bg):
    """Flatten a translucent foreground over an opaque background (returns RGBA)."""
    fr, fgc, fb, fa = fg
    br, bgc, bb = bg[0], bg[1], bg[2]
    return (
        round(fr * fa + br * (1 - fa)),
        round(fgc * fa + bgc * (1 - fa)),
        round(fb * fa + bb * (1 - fa)),
        1.0,
    )


def luminance(rgb):
    channels = []
    for channel in rgb:
        v = channel / 255.0
        channels.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(fg, bg):
    a, b = luminance(fg), luminance(bg)
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


def to_rgb(value):
    rgba = to_rgba(value)
    return None if rgba is None or rgba[3] == 0 else rgba[:3]


# Learning pages render on the light approved workspace (#F5F8FC) with white
# cards, so translucent tints must be composited over white card surfaces.
CARD_SURFACE = (255, 255, 255, 1.0)

# Rules that legitimately sit on a DARK surface, so their translucent background
# must be composited over that dark parent rather than over white.
# Verified: .btn-cel-secondary sits on .celebration-card (#0f172a) -> white text
# scores 17.85:1 there, so it is a true pass and not a failure.
DARK_SURFACE_PARENTS = {
    '.btn-cel': (15, 23, 42, 1.0),   # .celebration-card #0f172a
}



def declarations(text):
    out = {}
    for part in text.split(';'):
        if ':' not in part:
            continue
        key, _, val = part.partition(':')
        out[key.strip().lower()] = val.strip()
    return out


def inline_findings():
    findings = []
    for path in TEMPLATES:
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
        for match in re.finditer(r'style="([^"]*)"', src):
            decl = declarations(match.group(1))
            bg_raw = decl.get('background') or decl.get('background-color')
            colour = decl.get('color')
            if not bg_raw or not colour:
                continue
            bg_rgba = to_rgba(bg_raw)
            fg_rgba = to_rgba(colour)
            if bg_rgba is None or fg_rgba is None:
                continue
            # Text sits on a white card; flatten the tint before measuring.
            bg = composite(bg_rgba, CARD_SURFACE)
            fg = composite(fg_rgba, bg)
            ratio = contrast(fg, bg)
            if ratio < 4.5:
                line = src[:match.start()].count('\n') + 1
                findings.append((os.path.basename(path), line, bg_raw, colour, round(ratio, 2)))
    return findings


def css_findings():
    findings = []
    for path in CSS_FILES:
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
        for match in re.finditer(r'([^{}]+)\{([^{}]*)\}', src):
            selector = match.group(1).strip().splitlines()[-1].strip()
            if not selector:
                continue
            decl = declarations(match.group(2))
            bg_raw = decl.get('background') or decl.get('background-color')
            colour = decl.get('color')
            if not bg_raw or not colour or 'background' in colour:
                continue
            bg_rgba = to_rgba(bg_raw)
            fg_rgba = to_rgba(colour)
            if bg_rgba is None or fg_rgba is None:
                continue
            surface = next(
                (parent for prefix, parent in DARK_SURFACE_PARENTS.items()
                 if selector.startswith(prefix)),
                CARD_SURFACE)
            bg = composite(bg_rgba, surface)
            fg = composite(fg_rgba, bg)
            ratio = contrast(fg, bg)
            if ratio < 4.5:
                line = src[:match.start()].count('\n') + 1
                findings.append((os.path.basename(path), line, bg_raw, colour, round(ratio, 2), selector[:48]))
    return findings


if __name__ == '__main__':
    inline = inline_findings()
    css = css_findings()

    print('=' * 74)
    print('INLINE STYLE CONTRAST FAILURES (templates)')
    print('=' * 74)
    print('templates scanned:', len(TEMPLATES))
    print('failures        :', len(inline))
    for name, line, bg, fg, ratio in inline:
        print(f'  {name}:{line}  bg={bg}  text={fg}  {ratio}:1  FAIL')

    print()
    print('=' * 74)
    print('CSS RULE CONTRAST FAILURES (study/practice/quiz.css)')
    print('=' * 74)
    print('css files scanned:', len(CSS_FILES))
    print('failures        :', len(css))
    for name, line, bg, fg, ratio, sel in css:
        print(f'  {name}:{line}  bg={bg}  text={fg}  {ratio}:1  FAIL  {sel}')

    total = len(inline) + len(css)
    print()
    print(f'TOTAL CONTRAST FAILURES: {total}')
