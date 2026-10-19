import re
from bs4 import BeautifulSoup

with open('static/css/style.css', 'r', encoding='utf-8') as f:
    css_content = f.read()

rules = re.findall(r'([^{}]+)\{([^{}]+)\}', css_content)
svg_rules = {}
for sel, body in rules:
    if 'svg' in sel.lower() or 'nav-icon' in sel.lower():
        svg_rules[sel.strip()] = body.strip()

for tpath in ['templates/personal_dashboard.html', 'templates/career_dashboard.html']:
    print(f"\n=================== {tpath} ===================")
    with open(tpath, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    for i, svg in enumerate(soup.find_all('svg')):
        has_w_attr = 'width' in svg.attrs
        has_h_attr = 'height' in svg.attrs
        style_attr = svg.get('style', '')
        has_w_style = 'width' in style_attr
        has_h_style = 'height' in style_attr
        classes = svg.get('class', [])
        parent = svg.parent
        p_classes = parent.get('class', []) if parent else []
        p_id = parent.get('id', '') if parent else ''
        
        matched_css = []
        for rsel in svg_rules:
            for c in classes:
                if f".{c}" in rsel:
                    matched_css.append(rsel)
            for pc in p_classes:
                if f".{pc}" in rsel:
                    matched_css.append(rsel)
            if p_id and f"#{p_id}" in rsel:
                matched_css.append(rsel)
        
        is_constrained = (has_w_attr and has_h_attr) or (has_w_style and has_h_style) or (len(matched_css) > 0)
        
        if not is_constrained:
            print(f"UNCONSTRAINED SVG #{i}:")
            print(f"  Parent: <{parent.name} id='{p_id}' class='{p_classes}'>")
            print(f"  Attrs: {svg.attrs}")
            print(f"  Inner tags: {[c.name for c in svg.find_all(True)]}")
            print(f"  Raw: {str(svg)}")
