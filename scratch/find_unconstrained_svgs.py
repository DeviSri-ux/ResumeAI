import re
from bs4 import BeautifulSoup

# Load style.css and find all selectors targeting svg
with open('static/css/style.css', 'r', encoding='utf-8') as f:
    css_content = f.read()

rules = re.findall(r'([^{}]+)\{([^{}]+)\}', css_content)
svg_rules = {}
for sel, body in rules:
    if 'svg' in sel.lower():
        # check if it specifies width and height
        has_w = 'width' in body
        has_h = 'height' in body
        svg_rules[sel.strip()] = (has_w, has_h, body.strip())

print(f"Total CSS rules mentioning svg: {len(svg_rules)}")

templates_to_check = [
    'templates/personal_dashboard.html',
    'templates/career_dashboard.html',
    'templates/base.html'
]

for tpath in templates_to_check:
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
        
        # Check if any CSS rule matches svg class or parent class
        matched_css = []
        for rsel in svg_rules:
            # check if svg class is in rsel
            for c in classes:
                if f".{c}" in rsel:
                    matched_css.append(rsel)
            # check if parent class is in rsel
            for pc in p_classes:
                if f".{pc}" in rsel and 'svg' in rsel:
                    matched_css.append(rsel)
            if p_id and f"#{p_id}" in rsel and 'svg' in rsel:
                matched_css.append(rsel)
        
        is_constrained = (has_w_attr and has_h_attr) or (has_w_style and has_h_style) or (len(matched_css) > 0)
        
        status = "CONSTRAINED" if is_constrained else "!!! UNCONSTRAINED !!!"
        
        inner_elements = [c.name for c in svg.find_all(True)]
        
        if not is_constrained or 'circle' in inner_elements:
            print(f"\nSVG #{i} [{status}]: <svg class='{classes}'>")
            print(f"  Parent: <{parent.name} id='{p_id}' class='{p_classes}'>")
            print(f"  Attrs: {svg.attrs}")
            print(f"  Inner: {inner_elements}")
            print(f"  Matched CSS: {matched_css}")
            print(f"  Snippet: {str(svg)[:180]}")
