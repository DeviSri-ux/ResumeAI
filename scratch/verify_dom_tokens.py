import urllib.request

BASE = "http://127.0.0.1:5000"

css_files = [
    "/static/css/style.css",
    "/static/css/study.css",
    "/static/css/practice.css",
    "/static/css/quiz.css",
    "/static/css/search.css",
]

all_ok = True
print("VERIFYING CSS TOKENS ON LIVE SERVER:")
for css in css_files:
    url = BASE + css
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as resp:
        text = resp.read().decode('utf-8')
        has_deep_navy = "#071B3A" in text or "#071b3a" in text or "#0E2552" in text or "#0e2552" in text
        clay_count = text.count("#1c1916") + text.count("#13110f") + text.count("#d96b43")
        print(f"[{resp.status}] {css:30} | Has Deep Navy: {has_deep_navy} | Clay tokens: {clay_count}")
        if not has_deep_navy:
            all_ok = False
        if clay_count > 0:
            print(f"   WARNING: {css} has {clay_count} residual clay tokens")
            all_ok = False

if all_ok:
    print("[SUCCESS] All 5 CSS module stylesheets strictly enforce Deep Royal Navy visual model!")
else:
    print("[FAIL] Residual tokens found in stylesheets.")
