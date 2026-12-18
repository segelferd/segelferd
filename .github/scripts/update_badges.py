# Chrome Web Store kullanıcı sayısını mağaza sayfasından okuyup shields.io "endpoint" rozet dosyalarına yazar.
# shields.io'nun kendi Chrome Web Store rozeti "not found" döndüğü için bu yol kullanılıyor.
# Okunamazsa eski dosyaya dokunmaz, rozet son bilinen sayıyı göstermeye devam eder.
import json, re, sys, urllib.request

EXTENSIONS = [
    # (dosya, mağaza kimliği, renk)
    ("kickalert-chrome.json", "dlchkgjgcmbgpbdiiipibnpjfhipkbac", "53fc18"),
    ("grabpost-chrome.json", "ejkhdjmfnmcjclhpecgoiabcigmmpkia", "FF4500"),
]
USERS_RE = re.compile(r'>([\d][\d,.]*\+?)</span><span[^>]*>users?<')

def read_users(store_id):
    url = f"https://chromewebstore.google.com/detail/{store_id}?hl=en"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept-Language": "en-US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "replace")
    m = USERS_RE.search(html)
    return m.group(1) if m else None

failed = 0
for fname, store_id, color in EXTENSIONS:
    try:
        users = read_users(store_id)
    except Exception as e:
        users = None
        print(f"{fname}: hata {e}")
    if not users:
        failed += 1
        print(f"{fname}: kullanıcı sayısı okunamadı, dosya değişmedi")
        continue
    badge = {"schemaVersion": 1, "label": "Chrome", "message": f"{users} users", "color": color,
             "namedLogo": "googlechrome", "logoColor": "white"}
    with open(f"badges/{fname}", "w", encoding="utf-8") as f:
        json.dump(badge, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"{fname}: {users} users")

sys.exit(1 if failed == len(EXTENSIONS) else 0)
