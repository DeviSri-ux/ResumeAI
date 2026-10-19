import urllib.request
from bs4 import BeautifulSoup

html = urllib.request.urlopen('http://127.0.0.1:5000/career/dashboard').read().decode('utf-8')
soup = BeautifulSoup(html, 'html.parser')

print(f"Total SVGs rendered on career/dashboard: {len(soup.find_all('svg'))}")
for i, svg in enumerate(soup.find_all('svg')):
    parent = svg.parent
    gp = parent.parent if parent else None
    print(f"\n--- SVG #{i} ---")
    print(f"Parent: <{parent.name} id='{parent.get('id','')}' class='{parent.get('class',[])}' style='{parent.get('style','')}'>")
    if gp:
        print(f"Grandparent: <{gp.name} id='{gp.get('id','')}' class='{gp.get('class',[])}'>")
    print(f"SVG tag: {svg.attrs}")
    print(f"Inner elements: {[c.name for c in svg.find_all(True)]}")
    print(f"SVG raw:\n{str(svg)[:300]}")
