import urllib.request
import re
from bs4 import BeautifulSoup

for url in ['http://127.0.0.1:5000/dashboard', 'http://127.0.0.1:5000/career/dashboard']:
    print(f"\n================= {url} =================")
    html = urllib.request.urlopen(url).read().decode('utf-8')
    soup = BeautifulSoup(html, 'html.parser')
    for el in soup.find_all(True):
        classes = " ".join(el.get('class', []))
        el_id = el.get('id', '')
        style = el.get('style', '')
        combined = f"{el.name} #{el_id} .{classes} {style}".lower()
        if any(k in combined for k in ['circle', 'ring', 'progress', 'chart', 'loader', 'radial', 'pie', 'gauge', 'round', 'spinner', 'svg', 'canvas']):
            print(f"<{el.name} id='{el_id}' class='{classes}'> style='{style}'")

