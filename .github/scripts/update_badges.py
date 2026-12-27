# Mağazalardaki kullanıcı sayılarını okuyup shields.io "endpoint" rozet dosyalarına yazar (Chrome, Firefox, Edge).
# shields.io'nun kendi Chrome Web Store rozeti "not found" döndüğü için bu yol kullanılıyor.
# Okunamazsa eski dosyaya dokunmaz, rozet son bilinen sayıyı göstermeye devam eder.
import json, re, sys, urllib.request

EXTENSIONS = [
    # (dosya, mağaza, mağazadaki kimlik, renk)
    ("kickalert-chrome.json", "chrome", "dlchkgjgcmbgpbdiiipibnpjfhipkbac", "53fc18"),
    ("kickalert-firefox.json", "firefox", "kickalert", "53fc18"),
    ("kickalert-edge.json", "edge", "eojjllomnackghkodhhfnpncdmfdhica", "53fc18"),
    ("grabpost-chrome.json", "chrome", "ejkhdjmfnmcjclhpecgoiabcigmmpkia", "FF4500"),
    ("grabpost-firefox.json", "firefox", "grabpost-downloader-for-reddit", "FF4500"),
    ("ratedeck-chrome.json", "chrome", "mmdfoefgbboibaaaollodlkdcgkbfjpk", "3b82f6"),
]
STORES = {"chrome": ("Chrome", "googlechrome"), "firefox": ("Firefox", "firefoxbrowser"), "edge": ("Edge", "microsoftedge")}
USERS_RE = re.compile(r'>([\d][\d,.]*\+?)</span><span[^>]*>users?<')

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept-Language": "en-US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def count(value):
    # API sayı döndürmezse (alan yok, metin, eksi) okunamadı sayılır
    return f"{value:,}" if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None

def read_users(store, store_id):
    if store == "chrome":
        m = USERS_RE.search(fetch(f"https://chromewebstore.google.com/detail/{store_id}?hl=en"))
        return m.group(1) if m else None
    if store == "firefox":
        return count(json.loads(fetch(f"https://addons.mozilla.org/api/v5/addons/addon/{store_id}/")).get("average_daily_users"))
    return count(json.loads(fetch(f"https://microsoftedge.microsoft.com/addons/getproductdetailsbycrxid/{store_id}")).get("activeInstallCount"))

failed = 0
for fname, store, store_id, color in EXTENSIONS:
    try:
        users = read_users(store, store_id)
    except Exception as e:
        users = None
        print(f"{fname}: hata {e}")
    if not users:
        failed += 1
        print(f"{fname}: kullanıcı sayısı okunamadı, dosya değişmedi")
        continue
    label, logo = STORES[store]
    message = f"{users} user" if users == "1" else f"{users} users"
    badge = {"schemaVersion": 1, "label": label, "message": message, "color": color,
             "namedLogo": logo, "logoColor": "white"}
    with open(f"badges/{fname}", "w", encoding="utf-8") as f:
        json.dump(badge, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"{fname}: {message}")

sys.exit(1 if failed == len(EXTENSIONS) else 0)
