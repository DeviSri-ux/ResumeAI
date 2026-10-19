from bs4 import BeautifulSoup

with open('templates/personal_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

soup = BeautifulSoup(content, 'html.parser')

print("All SVGs in personal_dashboard.html:")
for i, svg in enumerate(soup.find_all('svg')):
    parent = svg.parent
    p_class = parent.get('class', [])
    p_id = parent.get('id', '')
    s_class = svg.get('class', [])
    print(f"SVG #{i}: <svg class='{s_class}'> inside <{parent.name} id='{p_id}' class='{p_class}'>")
    print("   content snippet:", str(svg)[:120])
