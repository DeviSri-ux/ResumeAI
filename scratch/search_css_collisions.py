import glob
import re

css_files = glob.glob('static/css/*.css')

keywords = ['svg', 'circle', 'path', 'rect', 'line', '.progress', '.ring', '.chart', '.loader', 'mask', 'spinner']

for filepath in css_files:
    print(f"\n=================== {filepath} ===================")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Strip comments
    content_no_comments = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
    
    # Match rule blocks
    rules = re.findall(r'([^{}]+)\{([^{}]+)\}', content_no_comments)
    for selector, body in rules:
        sel = selector.strip()
        for kw in keywords:
            # Check if selector is exactly or starts with or contains kw
            pattern = r'(^|[,\s>+~])' + re.escape(kw) + r'([,\s.:>+~]|$)'
            if re.search(pattern, sel, re.IGNORECASE):
                # Print selector and properties
                print(f"Rule: {sel}")
                for prop in body.strip().split(';'):
                    prop = prop.strip()
                    if prop and any(k in prop.lower() for k in ['width', 'height', 'fill', 'stroke', 'color', 'background', 'border', 'position', 'inset', 'top', 'transform', 'display']):
                        print(f"   {prop}")
                break
