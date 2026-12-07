"""Баннеры-превью для ссылок (assets/img/og/*.jpg): у каждой страницы свой — крупное слово и короткая строка.
Запуск после build.py, затем build.py ещё раз (нужен Playwright). Иконки делает src/images.py."""
import base64, hashlib, json, pathlib, html, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import CITY, CITY_IN, REGION, SAT
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "assets"; OUT = A / "img" / "og"; OUT.mkdir(parents=True, exist_ok=True)
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
F = "".join(f'@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(A/"fonts"/f)})}}' for n, f in [
    ("H", "oswald-cyrillic-600-normal.woff2"), ("HL", "oswald-latin-600-normal.woff2"),
    ("B", "golos-text-cyrillic-400-normal.woff2"), ("BL", "golos-text-latin-400-normal.woff2")])
ICON = "data:image/png;base64," + b64(A / "img" / "icon-600.png")

def split(title):
    """«Эвакуатор в Актобе» -> крупно «Актобе»; «Актобе — Атырау» -> «Атырау»; остальное — как есть."""
    t = title.replace("«", "").replace("»", "")
    if " — " in t:
        a, b = t.split(" — ", 1); return b, f"Эвакуатор {a} — {b}, межгород"
    for pre, sub in (("Эвакуатор в ", "Эвакуатор, вызов по городу и области"), ("Эвакуатор межгород ", "Межгород по всему Казахстану")):
        if t.startswith(pre):
            rest = t[len(pre):]
            if rest == SAT["v"][2:]: rest = SAT["name"]
            return rest.replace("из ", "Из "), sub
    if t.startswith("Межгород "): return "Межгород", "Из " + CITY + " по всему Казахстану"
    return t, f"Эвакуатор {CITY_IN} и {REGION.replace('ская область', 'ской области')}"

def og_html(title):
    big, sub = split(title)
    size = 132 if len(big) <= 9 else 106 if len(big) <= 12 else 84 if len(big) <= 15 else 66
    return f'''<html><head><style>{F}body{{margin:0}}
.b{{width:1200px;height:630px;position:relative;background:#0e0e0e;color:#fff;overflow:hidden}}
.ring{{position:absolute;right:-230px;top:-200px;width:620px;height:620px;border-radius:50%;border:46px solid #ffd200;box-sizing:border-box}}
.ic{{position:absolute;left:72px;top:64px;width:96px;height:96px}}
.nm{{position:absolute;left:186px;top:84px;font-family:H,HL;font-size:44px;text-transform:uppercase;letter-spacing:.02em;display:flex;gap:12px;align-items:center}}
.nm i{{font-style:normal;background:#ffd200;color:#0e0e0e;padding:2px 10px;border-radius:6px}}
h1{{position:absolute;left:72px;right:230px;bottom:190px;margin:0;font-family:H,HL;font-weight:600;font-size:{size}px;line-height:1;text-transform:uppercase}}
.s{{position:absolute;left:72px;bottom:96px;margin:0;font-family:B,BL;font-size:34px;color:#cfcfca}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:18px;background:#ffd200}}
</style></head><body><div class="b"><div class="ring"></div><img class="ic" src="{ICON}"><div class="nm">Эвакуатор <i>04</i></div>
<h1>{html.escape(big)}</h1><p class="s">{html.escape(sub)}</p><div class="bar"></div></div></body></html>'''

with sync_playwright() as p:
    b = p.chromium.launch()
    OG = json.loads((ROOT / "src" / "og_list.json").read_text()); man_p = OUT / "manifest.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    pg2 = b.new_page(viewport={"width": 1200, "height": 630}); n = 0
    for url, (slug, title) in OG.items():
        key = hashlib.md5(("e04-2" + title).encode()).hexdigest()
        if man.get(slug) == key and (OUT / f"{slug}.jpg").exists(): continue
        pg2.set_content(og_html(title)); pg2.wait_for_timeout(150); pg2.screenshot(path=str(OUT / f"{slug}.jpg"), type="jpeg", quality=86); man[slug] = key; n += 1
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=1)); b.close()
print("og rendered", n)
