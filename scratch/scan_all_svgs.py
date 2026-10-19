import glob
import re
from bs4 import BeautifulSoup

# Collect all CSS selectors targeting SVG
with open('static/css/style.css', 'r', encoding='utf-8') as f:
    css = f.read()

rules = re.findall(r'([^{}]+)\{([^{}]+)\}', css)
svg_selectors = []
for sel, body in rules:
    if 'width' in body and 'height' in body:
        for s in sel.split(','):
            s = s.strip()
            if 'svg' in s or any(k in s for k in ['logo', 'icon', 'chevron', 'nav']):
                svg_selectors.append((s, body.strip()))

print(f"Loaded {len(svg_selectors)} SVG sizing rules from style.css")

# Check all templates
all_templates = glob.glob('templates/**/*.html', recursive=True)
unconstrained = []

for t in all_templates:
    with open(t, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    for i, svg in enumerate(soup.find_all('svg')):
        has_w = 'width' in svg.attrs or 'width' in svg.get('style', '')
        has_h = 'height' in svg.attrs or 'height' in svg.get('style', '')
        if has_w and has_h:
            continue
        
        # Check parent classes and SVG classes
        classes = svg.get('class', [])
        parent = svg.parent
        p_classes = parent.get('class', []) if parent else []
        p_id = parent.get('id', '') if parent else ''
        
        matched = False
        for s, body in svg_selectors:
            for c in classes:
                if f".{c}" in s:
                    matched = True
                    break
            for pc in p_classes:
                if f".{pc}" in s:
                    matched = True
                    break
            if p_id and f"#{p_id}" in s:
                matched = True
                break
            if matched:
                break
                
        if not matched:
            unconstrained.append((t, i, parent.name, p_classes, p_id, str(svg)[:100]))

print(f"\nTotal unconstrained SVGs found across ALL templates: {len(unconstrained)}")
for item in unconstrained:
    print(f"File: {item[0]}, SVG #{item[1]}, Parent: <{item[2]} class='{item[3]}' id='{item[4]}'>")
    print(f"   Snippet: {item[5]}")
