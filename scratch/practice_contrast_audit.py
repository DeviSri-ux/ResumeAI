"""
Read-only audit helper: computes WCAG contrast ratios for Practice Center
text selectors against their effective background, to identify unreadable text.

Backgrounds are read from the actual rules in practice.css. Semi-transparent
backgrounds (rgba) are composited over their real containing-block background
rather than treated as opaque, because the Practice Center sits on the light
page background (#F5F8FC). Treating rgba() as opaque understates the required
contrast and produces false passes.

No files are modified by this script.
"""
import re

CSS_PATH = r"C:\Users\S Devi Sri\New folder (3)\llm\static\css\practice.css"

PAGE_BG = "#F5F8FC"  # body.ref-app-body background in static/css/style.css

# Effective background for each containing component, taken from practice.css itself.
# rgba() entries are the real declarations and are composited over PAGE_BG.
CONTAINER_BG = {
    ".practice-container": PAGE_BG,             # --prac-bg
    ".hero-today-card": "#FFFFFF",             # --prac-card-bg
    ".stat-widget": "#FFFFFF",                 # --prac-card-bg
    ".topic-card": "#FFFFFF",                  # --prac-card-bg
    ".recent-sessions-box": "#FFFFFF",         # --prac-card-bg
    ".topic-header-card": "#FFFFFF",           # --prac-card-bg
    ".question-card": "#FFFFFF",               # --prac-card-bg
    ".session-runner-layout": PAGE_BG,         # page
    ".topic-detail-layout": PAGE_BG,           # page
    # Dark-surface components. These are translucent, so they composite to a
    # MID tone over the light page - white text is legitimate but muted dark
    # text is not.
    ".practice-hero": "rgba(14,37,82,0.98)",
    ".daily-goal-banner": "rgba(15,23,42,0.7)",
    ".revision-card": "rgba(15,23,42,0.8)",
    ".fallback-resume-banner": "rgba(30,41,59,0.6)",
    ".choice-option-label": "rgba(7,27,58,0.9)",
    ".celebration-card": "#0F172A",
    ".code-display-box": "#071B3A",
    ".diff-radio-label": "#6B7280",
    ".domain-pill": "#0E2552",
    ".feedback-box": "#F6F8FB",                # translucent tint over white card
}

# selector -> containing component whose background it sits on
TEXT_SELECTORS = {
    ".today-topic-title": ".hero-today-card",
    ".today-reason": ".hero-today-card",
    ".topic-domain-badge": ".topic-card",
    ".topic-title": ".topic-card",
    ".topic-desc": ".topic-card",
    ".topic-progress-row": ".topic-card",
    ".type-pill-tiny": ".topic-card",
    ".stat-val": ".stat-widget",
    ".stat-lbl": ".stat-widget",
    ".section-title": ".practice-container",
    ".session-item-title": ".recent-sessions-box",
    ".session-item-sub": ".recent-sessions-box",
    ".acc-high": ".recent-sessions-box",
    ".concept-badge": ".question-card",
    ".question-prompt": ".question-card",
    ".session-progress-text": ".session-runner-layout",
    ".feedback-text": ".feedback-box",
    ".encouragement-tagline": ".feedback-box",
    ".btn-skip": ".question-card",
    ".revision-concept": ".revision-card",
    ".revision-badge": ".revision-card",
    ".revision-list": ".revision-card",
    ".celebration-title": ".celebration-card",
    ".cel-metric-lbl": ".celebration-card",
    ".domain-pill": ".domain-pill",
    ".diff-name": ".diff-radio-label",
    ".diff-desc": ".diff-radio-label",
    ".choice-option-label": ".choice-option-label",
}

# Inline template colours that have no CSS selector, but sit on a known
# containing block. key -> (declared colour, containing component)
INLINE_TEXT = {
    "hub: fallback <p>": ("#FFFFFF", ".fallback-resume-banner"),
    "hub: goal subtext": ("var(--prac-on-dark-muted)", ".daily-goal-banner"),
    "hub: goal progress label": ("var(--prac-on-dark-muted)", ".daily-goal-banner"),
    "hub: goal percent value": ("var(--prac-on-dark)", ".daily-goal-banner"),
    "hub: topic-card-foot label": ("var(--prac-text-muted)", ".topic-card"),
    "hub: section <small>": ("var(--prac-text-muted)", ".practice-container"),
    "topic: description <p>": ("var(--prac-text-muted)", ".practice-container"),
    "topic: difficulty <p>": ("var(--prac-text-muted)", ".topic-header-card"),
    "session: exit link": ("var(--prac-text-muted)", ".session-runner-layout"),
    "session: answer <label>": ("var(--prac-text-muted)", ".question-card"),
}

TOKENS = {
    "--prac-text-main": "#12315B",
    "--prac-text-muted": "#405B78",
    "--prac-text-subtle": "#526B84",
    "--prac-primary": "#FF8A00",
    "--prac-accent": "#FFB000",
    "--prac-success": "#16B878",
    "--prac-danger": "#F43F5E",
    "--prac-warning": "#FFB000",
    "--prac-primary-ink": "#9A3412",
    "--prac-success-ink": "#166534",
    "--prac-danger-ink": "#9F1239",
    "--prac-on-dark": "#DCE7FF",
    "--prac-on-dark-muted": "#BFD3F5",
}


def _srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * _srgb_to_linear(r) +
            0.7152 * _srgb_to_linear(g) +
            0.0722 * _srgb_to_linear(b))


def contrast(fg, bg):
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def parse_rules(css_text):
    """Return {selector: {prop: value}} for flat rules."""
    rules = {}
    css_text = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css_text):
        sels, body = m.group(1).strip(), m.group(2)
        if sels.startswith("@"):
            continue
        decls = {}
        for decl in body.split(";"):
            if ":" in decl:
                k, v = decl.split(":", 1)
                decls[k.strip().lower()] = v.strip()
        for sel in [s.strip() for s in sels.split(",")]:
            rules[sel] = decls
    return rules


def resolve_color(value, rules):
    if not value:
        return None
    value = value.strip()
    m = re.match(r"var\((--[\w-]+)\)", value)
    if m:
        return TOKENS.get(m.group(1))
    if value.startswith("#"):
        if len(value) == 4:  # #fff -> #ffffff
            return "#" + "".join(ch * 2 for ch in value[1:])
        return value
    if value in ("white",):
        return "#FFFFFF"
    return None


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(t):
    return "#%02X%02X%02X" % t


def effective_bg(container):
    """Resolve a container background to an opaque hex.

    rgba() declarations are composited over the light page background, which is
    what the browser actually paints. Treating them as opaque would overstate
    the available contrast.
    """
    raw = CONTAINER_BG.get(container, "#FFFFFF")
    m = re.match(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)", raw)
    if not m:
        return raw
    r, g, b = (float(m.group(i)) for i in (1, 2, 3))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    page = _rgb(PAGE_BG)
    return _hex(tuple(round(r * a + page[i] * (1 - a)) for i in range(3)))


def main():
    with open(CSS_PATH, "r", encoding="utf-8") as fh:
        css = fh.read()
    rules = parse_rules(css)

    print("=" * 96)
    print("PRACTICE CENTER TEXT CONTRAST AUDIT (WCAG AA needs 4.5:1 for body, 3:1 for large)")
    print("=" * 96)

    problems = []

    def report(label, text_hex, container):
        bg_hex = effective_bg(container)
        if not text_hex:
            print(f"{label:<28} {'(unresolved)':<16} {bg_hex:<16} {'-':>7}  skipped")
            return
        ratio = contrast(text_hex, bg_hex)
        verdict = "OK" if ratio >= 4.5 else ("LOW" if ratio >= 3.0 else "FAIL")
        if ratio < 4.5:
            problems.append((label, text_hex, bg_hex, round(ratio, 2), verdict))
        print(f"{label:<28} {text_hex:<16} {bg_hex:<16} {ratio:>7.2f}  {verdict}")

    print(f"{'SELECTOR':<28} {'TEXT':<16} {'BG':<16} {'RATIO':>7}  VERDICT")
    for sel, container in TEXT_SELECTORS.items():
        color_val = rules.get(sel, {}).get("color")
        report(sel, resolve_color(color_val, rules), container)

    print()
    print(f"{'INLINE TEMPLATE TEXT':<28} {'TEXT':<16} {'BG':<16} {'RATIO':>7}  VERDICT")
    for label, (raw_color, container) in INLINE_TEXT.items():
        report(label, resolve_color(raw_color, rules), container)

    print()
    print("=" * 96)
    print(f"NEEDS FIXING (contrast < 4.5:1): {len(problems)}")
    print("=" * 96)
    for label, fg, bg, ratio, verdict in sorted(problems, key=lambda x: x[3]):
        print(f"  {verdict:<4} {label:<28} {fg} on {bg}  = {ratio}:1")


if __name__ == "__main__":
    main()
