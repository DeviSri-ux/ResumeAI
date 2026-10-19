import re

with open('static/css/style.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Find rules with border-radius: 50% or border-radius: 100% or radial or mask or ring or circle
blocks = re.findall(r'([^{}]+)\{([^{}]+)\}', css)

print(f"Total CSS rule blocks: {len(blocks)}")

matches = []
for selector, body in blocks:
    sel = selector.strip()
    b = body.strip().lower()
    if ('border-radius: 50%' in b or 'border-radius: 100%' in b or 'border-radius: 9999px' in b or 'circle' in sel.lower() or 'ring' in sel.lower() or 'radial' in b):
        # check width, height, background
        matches.append((sel, body.strip()))

print(f"Matched {len(matches)} circular rules:")
for sel, body in matches:
    if any(k in body.lower() for k in ['white', '#fff', '#ffffff', '255, 255, 255', 'width: 100%', 'position: absolute', 'position: fixed', 'height: 100%']):
        print(f"\n--- Selector: {sel} ---")
        for line in body.split(';'):
            line = line.strip()
            if any(k in line.lower() for k in ['width', 'height', 'border', 'background', 'position', 'inset', 'top', 'left', 'transform']):
                print(f"   {line}")
