import re
from bs4 import BeautifulSoup
import glob

# Load style.css
with open('static/css/style.css', 'r', encoding='utf-8') as f:
    css_content = f.read()

for template_file in glob.glob('templates/**/*.html', recursive=True):
    with open(template_file, 'r', encoding='utf-8') as f:
        content = f.read()
    if '<circle' not in content:
        continue
    soup = BeautifulSoup(content, 'html.parser')
    for i, svg in enumerate(soup.find_all('svg')):
        if not svg.find('circle'):
            continue
        classes = svg.get('class', [])
        parent = svg.parent
        p_classes = parent.get('class', []) if parent else []
        p_id = parent.get('id', '') if parent else ''
        style = svg.get('style', '')
        
        # Check if parent or svg has width/height in css
        matched = []
        for p in p_classes:
            if f".{p} svg" in css_content:
                matched.append(f".{p} svg")
        for c in classes:
            if f".{c}" in css_content:
                matched.append(f".{c}")
        if p_id and f"#{p_id} svg" in css_content:
            matched.append(f"#{p_id} svg")
            
        print(f"\n{template_file} SVG #{i}:")
        print(f"  Parent: <{parent.name} id='{p_id}' class='{p_classes}'>")
        print(f"  SVG class: {classes}, style: '{style}'")
        print(f"  Inner: {[c.name for c in svg.find_all(True)]}")
        print(f"  Matched CSS: {matched}")
