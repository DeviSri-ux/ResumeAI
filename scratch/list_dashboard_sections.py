from bs4 import BeautifulSoup

with open('templates/personal_dashboard.html', 'r', encoding='utf-8') as f:
    soup = BeautifulSoup(f.read(), 'html.parser')

main = soup.find('main')
if main:
    print(f"Main class: {main.get('class')}")
    for i, child in enumerate(main.children):
        if child.name:
            print(f"Section {i}: <{child.name} id='{child.get('id','')}' class='{child.get('class',[])}'>")
else:
    print("No main tag found")
