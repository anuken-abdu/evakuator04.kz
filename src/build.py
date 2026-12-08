# -*- coding: utf-8 -*-
"""Генератор сайта эвакуатора: python3 src/build.py → dist/"""
import html, json, pathlib, shutil, datetime
from data import *

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
VER = datetime.datetime.now().strftime("%y%m%d%H%M")
TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)
INDEXNOW_KEY = "e04" + __import__("hashlib").md5(SITE.encode()).hexdigest()[:24]   # ключ IndexNow (Bing — поиск ChatGPT)
WA_URL = lambda t=WA_TEXT: f"https://wa.me/{WA}?text=" + __import__("urllib.parse").parse.quote(t)

P = {
    "truck": '<path d="M2 16V7h11v9"/><path d="M13 10h4l3 3v3h-7"/><circle cx="6" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/><path d="M2 16h2M8 16h7"/>',
    "car": '<path d="M3 15v-3l2-5h14l2 5v3"/><path d="M3 15h18v2H3z"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/><path d="M6 12h12"/>',
    "suv": '<path d="M2.5 15v-4l1.5-4h13l3 4h1.5v4"/><path d="M2.5 15h19v2h-19z"/><circle cx="7" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/><path d="M10 7v4M2.5 11h19"/>',
    "crash": '<path d="M3 16v-3l2-4h7l2 4"/><path d="M3 16h11"/><circle cx="6.5" cy="17" r="1.6"/><path d="M17 4l1 3 3-1-2 3 3 2-3 .5.5 3-2.5-2"/>',
    "engine": '<path d="M4 10h3l1-2h6l1 2h2v2h2v4h-2v2h-3l-1 1H8l-1-1H4z"/><path d="M11 11l-1 3h2l-1 3"/>',
    "route": '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "wa": '<path d="M20.5 11.7a8.5 8.5 0 0 1-12.6 7.4L3.5 20.5l1.4-4.3a8.5 8.5 0 1 1 15.6-4.5z"/><path d="M8.8 8.6c.2-.5.5-.5.8-.5h.5c.2 0 .4 0 .5.4l.7 1.6c0 .2 0 .4-.1.5l-.5.6c-.1.2-.1.3 0 .5.5.9 1.3 1.7 2.3 2.2.2.1.3.1.5-.1l.6-.7c.1-.2.3-.2.5-.1l1.6.8c.2.1.3.2.3.3 0 .7-.4 1.4-1 1.6-.7.3-1.6.3-3.4-.6a8.8 8.8 0 0 1-3.2-3.1c-.7-1.2-.8-2.2-.1-3.6z"/>',
    "pin": '<path d="M12 21s-7-6.1-7-11.5A7 7 0 0 1 19 9.5C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "chev": '<path d="M6 9l6 6 6-6"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h.01M4 12h.01M4 18h.01"/>',
    "ig": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".9" fill="currentColor"/>',
    "back": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4.5"/><circle cx="12" cy="3.6" r="1.1"/><circle cx="9" cy="13.5" r="1.3"/><circle cx="15" cy="13.5" r="1.3"/><path d="M9.5 17h5M2 13v3M22 13v3"/>',
    "head": '<path d="M4 13v-1a8 8 0 0 1 16 0v1"/><path d="M4 13a2 2 0 0 1 2-2h1v6H6a2 2 0 0 1-2-2zM20 13a2 2 0 0 0-2-2h-1v6h1a2 2 0 0 0 2-2z"/><path d="M18 17c0 2-2 3-5 3h-1"/><circle cx="12" cy="10" r="2.6"/><path d="M8.8 16.2a4.2 4.2 0 0 1 6.4 0"/>',
    "send": '<path d="M4 12l16-8-6 16-3-7z"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.6-3 8.4-7 10-4-1.6-7-5.4-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
}
WA_PATH = "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"
def ic(n, cls="i"):
    if n == "wa": return f'<svg class="{cls} i-wa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="{WA_PATH}"/></svg>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{P[n]}</g></svg>'

def logo(): return f'<a class="logo" href="/" aria-label="{BRAND} — на главную"><img src="/assets/img/icon-44.webp?v={VER}" srcset="/assets/img/icon-88.webp?v={VER} 2x" width="44" height="44" alt=""><b>Эвакуатор</b><i>04</i></a>'

NAV = [("/uslugi/", "Услуги"), ("/mezhgorod/", "Межгород"), (f"/{SAT['slug']}/", SAT["name"]), ("/voprosy/", "Вопросы"), ("/kontakty/", "Контакты")]

def cta(cls="", call_label=None):
    return f'''<div class="cta-b {cls}"><a class="btn btn-a" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>{call_label or PHONE_LOCAL}</span></a><a class="btn btn-w" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>WhatsApp</span></a></div>'''
def bigtel(small="Звоните диспетчеру"):
    return f'''<div class="tel-b"><a class="bigtel" href="tel:{TEL}" data-ev="call"><small>{small}</small><span>{PHONE_LOCAL}</span></a>
<a class="walink" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>Написать в WhatsApp — можно отправить геолокацию</span>{ic("arrow")}</a></div>'''

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=page" if h == cur else ""}>{n}</a></li>' for h, n in NAV)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
<header class="hdr"><div class="wrap hdr-in">{logo()}
<nav class="nav" id="nav" aria-label="Основное меню"><ul>{items}</ul></nav>
<a class="hdr-ph" href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a>
<button class="burger" type="button" aria-label="Меню" aria-controls="nav" aria-expanded="false">{ic("menu", "i i-o")}{ic("close", "i i-c")}</button></div></header>'''

def footer():
    svc = "".join(f'<li><a href="/uslugi/{s["slug"]}/">{s["short"]}</a></li>' for s in SERVICES)
    rts = "".join(f'<li><a href="/mezhgorod/{r[0]}/">{CITY} — {r[1]}</a></li>' for r in ROUTES)
    pages = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in NAV)
    return f'''<footer class="ftr"><div class="wrap">
<div class="ftr-top"><a class="ftr-tel" href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a><p>{HOURS + ". " if HOURS else ""}{CITY}, {SAT["name"]}, {REGION}, межгород по всему Казахстану.</p></div>
<div class="ftr-g"><div class="f-col"><h4>Услуги</h4><ul>{svc}<li><a href="/mezhgorod/">Межгород</a></li></ul></div>
<div class="f-col"><h4>Межгород</h4><ul>{rts}</ul></div>
<div class="f-col"><h4>Сайт</h4><ul>{pages}<li><a href="/prilozhenie/" data-install>Скачать приложение</a></li><li><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">WhatsApp</a></li>{f'<li><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram {INSTAGRAM_NICK}</a></li>' if INSTAGRAM else ""}</ul></div></div>
<div class="ftr-b">{logo()}<span>© {datetime.date.today().year} {BRAND}</span><a href="/politika/">Политика конфиденциальности</a><a href="{DEV_URL}" target="_blank" rel="noopener">Разработка и продвижение {DEV_NAME}</a></div></div></footer>
<div class="fl" aria-label="Навигация по странице"><button class="fl-b fl-back" type="button" aria-label="Назад" hidden>{ic("back")}</button><button class="fl-b fl-top" type="button" aria-label="Наверх" hidden>{ic("up")}</button></div>
<div class="fab"><a class="fab-b fab-wa" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa" aria-label="Написать в WhatsApp">{ic("wa")}</a><a class="fab-b fab-tel" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}</a><button class="fab-b fl-chat" type="button" aria-label="Онлайн-менеджер: задать вопрос" aria-controls="chat" aria-expanded="false">{ic("head")}<span>Менеджер</span></button></div>
<section class="chat" id="chat" role="dialog" aria-label="Онлайн-помощник" hidden><div class="chat-h"><span class="chat-av">{ic("head")}</span><b>Менеджер {BRAND}</b><small>Онлайн-помощник, отвечает сразу</small><button class="chat-x" type="button" aria-label="Закрыть чат">{ic("close")}</button></div>
<div class="chat-b" id="chatB" aria-live="polite"></div><div class="chat-q" id="chatQ"></div>
<form class="chat-f" id="chatF" autocomplete="off"><label class="sr" for="chatI">Ваш вопрос</label><input id="chatI" type="text" maxlength="500" placeholder="Напишите вопрос…"><button type="submit" aria-label="Отправить">{ic("send")}</button></form></section>'''

ORG = {"@context": "https://schema.org", "@type": "AutomotiveBusiness", "@id": SITE + "/#org", "name": BRAND,
       "url": SITE + "/", "telephone": PHONE, "image": SITE + "/assets/img/og/home.jpg", "logo": SITE + "/icon-512.png",
       "description": LEAD, "priceRange": "по запросу",
       "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": REGION, "addressCountry": "KZ"},
       "areaServed": [{"@type": "City", "name": CITY}, {"@type": "City", "name": SAT["name"]}, {"@type": "AdministrativeArea", "name": REGION}, {"@type": "Country", "name": "Казахстан"}],
       "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "customer service", "availableLanguage": ["ru", "kk"]},
       "sameAs": [f"https://wa.me/{WA}"] + ([INSTAGRAM] if INSTAGRAM else [])}
if WORK_24:
    ORG["openingHoursSpecification"] = {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}

def ld_crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (h, n) in enumerate(items)]}
def ld_faq(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
def ld_svc(name, desc, url, area=None):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc, "serviceType": "Эвакуация автомобилей",
            "provider": {"@id": SITE + "/#org"}, "url": SITE + url, "areaServed": area or [{"@type": "City", "name": CITY}, {"@type": "Country", "name": "Казахстан"}]}

OG = {}   # url → (файл, заголовок)
def page(url, title, desc, body, cur="", ld=(), crumbs=None, og=None, og_title=None):
    og = og or ("home" if url == "/" else url.strip("/").replace("/", "-"))
    if url not in ("/404/", "/offline/"): OG[url] = (og, og_title or title.split(" — ")[0].split(" | ")[0])
    lds = [ORG] + list(ld)
    if crumbs: lds.append(ld_crumbs([("/", "Главная")] + crumbs))
    if url == "/": lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "ru"})
    tag_id = "" if GTM_ID else (GA_ID or GADS_ID)
    gtm = ("".join(f'<script async src="https://www.googletagmanager.com/gtm.js?id={x}"></script>' for x in (GTM_ID, GTM_GA_ID) if x)
           + "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());"
           + "".join(f"gtag('config','{x}');" for x in (GA_ID, GADS_ID) if x) + "</script>") if GTM_ID else ""
    ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={tag_id}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());'
          + "".join(f'gtag("config","{x}");' for x in (GA_ID, GADS_ID) if x) + "</script>") if tag_id else ""
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Хлебные крошки"><ol><li><a href="/">Главная</a></li>' + "".join(
            f'<li><a href="{h}">{n}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{n}</li>' for i, (h, n) in enumerate(crumbs)) + "</ol></nav>"
    body = body.replace("<!--CRUMBS-->", cr)
    cfg = json.dumps({"api": "https://evakuator04.vercel.app", "ads": [GADS_ID, GADS_CALL_LABEL, GADS_WA_LABEL], "tel": TEL, "phone": PHONE_LOCAL, "wa": WA, "h24": WORK_24, "hours": HOURS, "ig": INSTAGRAM, "city": CITY, "sat": [SAT["slug"], SAT["name"]], "routes": [[r[0], r[1]] for r in ROUTES]}, ensure_ascii=False)
    full = SITE + url
    return f'''<!doctype html>
<html lang="ru"><head>{gtm}
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{ga}
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#ffffff"><meta name="geo.region" content="{GEO_REGION}"><meta name="geo.placename" content="{CITY}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_KZ"><meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{full}">
<meta property="og:image" content="{SITE}/assets/img/og/{og}.jpg?v={VER}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{BRAND}"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preload" href="/assets/fonts/oswald-cyrillic-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/golos-text-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={VER}">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)}
</head><body>
{header(cur)}
<main id="main">
{body}
</main>
{footer()}
<script>window.EV={cfg};window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script defer src="/_vercel/insights/script.js"></script><script src="/assets/app.js?v={VER}" defer></script>
</body></html>'''

def write(url, content):
    p = DIST / "404.html" if url == "/404/" else (DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")

# ---------- блоки ----------
def blk(title, inner, sub="", dark=False, link=None):
    lk = f'<a class="lnk" href="{link[1]}">{link[0]} {ic("arrow")}</a>' if link else ""
    return f'''<section class="blk{" blk-d" if dark else ""}"><div class="wrap blk-in"><div class="blk-l"><h2>{title}</h2>{f"<p>{sub}</p>" if sub else ""}{lk}</div><div class="blk-r">{inner}</div></div></section>'''
def svc_rows(exclude=None):
    li = "".join(f'<li><a href="/uslugi/{s["slug"]}/"><span class="rw-t">{s["short"]}</span><span class="rw-d">{s["text"]}</span>{ic("arrow", "i rw-a")}</a></li>' for s in SERVICES if s["slug"] != exclude)
    li += f'<li><a href="/mezhgorod/"><span class="rw-t">Межгород</span><span class="rw-d">{CITY_FROM[0].upper() + CITY_FROM[1:]} в любой город Казахстана и обратно.</span>{ic("arrow", "i rw-a")}</a></li>'
    return f'<ul class="rows">{li}</ul>'
def board(exclude=None):
    rows = "".join(f'<li><a href="/mezhgorod/{r[0]}/"><span class="bd-f">{CITY}</span><span class="bd-x">{ic("arrow")}</span><span class="bd-t">{r[1]}</span><span class="bd-s">и обратно</span></a></li>' for r in ROUTES if r[0] != exclude)
    return f'<div class="board"><div class="bd-h"><span>Откуда</span><span></span><span>Куда</span><span></span></div><ul>{rows}</ul></div>'
def steps():
    return '<ol class="st">' + "".join(f'<li><div><b>{t}</b><p>{d}</p></div></li>' for t, d in STEPS) + "</ol>"
def call_info():
    return '<dl class="sheet">' + "".join(f'<div><dt>{t}</dt><dd>{d}</dd></div>' for t, d in CALL_INFO) + "</dl>"
def faq_html(faq):
    return '<div class="faq">' + "".join(f'<details><summary>{q}{ic("chev")}</summary><p>{a}</p></details>' for q, a in faq) + "</div>"
def ck(items):
    return '<ul class="lst">' + "".join(f'<li>{x}</li>' for x in items) + "</ul>"
def area_sec():
    t = ", ".join(f'<a href="/{SAT["slug"]}/">{x}</a>' if x == SAT["name"] else x for x in TOWNS)
    return blk("Где работаем", f'<p class="ar">{CITY} и все районы города</p><p class="ar ar-2">{t}</p><p class="ar-3">{", ".join(DISTRICT_CENTERS)} и другие населённые пункты области</p>', f"Весь {CITY}, города и районы {REGION_PO}, трассы. Межгород — по всему Казахстану.")
def call_band(title="Нужен эвакуатор?", sub="Звоните или пишите — уточним детали и назовём стоимость до выезда."):
    return f'''<section class="band"><div class="wrap band-in"><div class="band-t"><h2>{title}</h2><p>{sub}</p></div>{bigtel("Позвонить")}</div></section>'''
def ph(h1, lead, photo=None):
    return f'''<section class="ph"><div class="wrap ph-in"><!--CRUMBS--><h1>{h1}</h1><p>{lead}</p>{cta()}</div></section>'''

# ---------- страницы ----------
def build_home():
    body = f"""<section class="hero"><div class="wrap hero-in">
<h1>Эвакуатор<br>{CITY_IN}</h1>
<p class="hero-s">По городу, области и межгород по всему Казахстану. Легковые автомобили, внедорожники, грузовики, спецтехника и сельхозтехника{", круглосуточно" if WORK_24 else ""}.</p>
{bigtel()}</div>
<div class="wrap hero-art"><img src="/assets/img/truck-1000.webp?v={VER}" srcset="/assets/img/truck-640.webp?v={VER} 640w, /assets/img/truck-1000.webp?v={VER} 1000w, /assets/img/truck-1400.webp?v={VER} 1400w" sizes="(min-width: 1100px) 1000px, 94vw" width="1000" height="394" fetchpriority="high" alt="Эвакуатор-платформа {BRAND} {CITY_IN}"></div></section>
{blk("Что перевозим", svc_rows(), "Автомобиль едет на платформе, а не на тросе.")}
<section class="blk blk-d"><div class="wrap"><div class="bd-top"><h2>Межгород {CITY_FROM}</h2><a class="lnk" href="/mezhgorod/">Все направления {ic("arrow")}</a></div>{board()}
<p class="bd-more">А также {", ".join(OTHER_CITIES)} и другие города Казахстана.</p></div></section>
{blk("Как вызвать", steps(), "От звонка до доставки.")}
{blk("Что сказать при звонке", call_info(), "Так мы быстрее найдём машину и точнее назовём стоимость.")}
{area_sec()}
{blk("Вопросы", faq_html(FAQ[:6]), "", link=("Все вопросы", "/voprosy/"))}
{call_band()}"""
    write("/", page("/", f"Эвакуатор {CITY} — вызов эвакуатора по городу и межгород{', круглосуточно' if WORK_24 else ''}",
                    f"Эвакуатор {CITY_IN}: по городу, области и межгород по всему Казахстану. Легковые, внедорожники, грузовой эвакуатор, спецтехника, после ДТП. {('Круглосуточно. ' if WORK_24 else '')}Тел. {PHONE_LOCAL}.",
                    body, "/", [ld_faq(FAQ[:6])], og_title=f"Эвакуатор {CITY_IN}"))

def build_services():
    body = f"""{ph(f"Услуги эвакуатора {CITY_IN}", f"Перевозим автомобили, грузовики и спецтехнику {CITY_PO}, области и всему Казахстану.")}
{blk("Что перевозим", svc_rows())}{blk("Как вызвать", steps())}{blk("Что сказать при звонке", call_info())}{call_band()}"""
    write("/uslugi/", page("/uslugi/", f"Услуги эвакуатора {CITY_IN} — {BRAND}", f"Эвакуация легковых автомобилей, кроссоверов, внедорожников, грузовой эвакуатор, перевозка спецтехники и сельхозтехники, после ДТП и при поломке, межгород по Казахстану. {CITY} и область.", body, "/uslugi/", crumbs=[("/uslugi/", "Услуги")]))
    for s in SERVICES:
        url = f'/uslugi/{s["slug"]}/'
        body = f"""{ph(s["name"], s["text"])}
{blk("Что входит", ck(s["points"]))}{blk("Что сказать при звонке", call_info())}{blk("Как вызвать", steps())}
{blk("Вопросы", faq_html(s["faq"] + FAQ[1:3]))}{blk("Другие услуги", svc_rows(exclude=s["slug"]))}{call_band()}"""
        write(url, page(url, f'{s["name"]} — {BRAND}', f'{s["text"]} Тел. {PHONE_LOCAL}.', body, "/uslugi/",
                        [ld_svc(s["name"], s["text"], url), ld_faq(s["faq"] + FAQ[1:3])], crumbs=[("/uslugi/", "Услуги"), (url, s["short"])], og_title=s["short"]))

def build_routes():
    rfaq = [("Как рассчитывается стоимость межгорода?", "Зависит от расстояния, типа автомобиля и его состояния. Назовите маршрут и марку машины — посчитаем стоимость до выезда."),
            ("Можно заказать перевозку заранее?", "Да. Согласуем дату и время погрузки и адрес доставки."),
            ("Перевозите в обратную сторону?", f"Да, забираем автомобили из других городов и везём {CITY_TO}.")]
    body = f"""{ph(f"Эвакуатор межгород {CITY_FROM}", f"Перевозим автомобили, грузовики и спецтехнику {CITY_FROM} в любой город Казахстана и обратно.")}
<section class="blk blk-d"><div class="wrap"><div class="bd-top"><h2>Направления</h2></div>{board()}<p class="bd-more">А также {", ".join(OTHER_CITIES)} и другие города Казахстана.</p></div></section>
{blk("Как проходит перевозка", ck(["Согласуем маршрут, дату и время погрузки", "Грузим автомобиль на платформу и фиксируем ремнями", "Везём по трассе до города назначения", "Передаём автомобиль по адресу: дом, сервис или стоянка"]))}
{blk("Что сказать при звонке", call_info())}{blk("Вопросы о межгороде", faq_html(rfaq))}{call_band("Нужна перевозка в другой город?")}"""
    write("/mezhgorod/", page("/mezhgorod/", f"Эвакуатор межгород {CITY_FROM} по Казахстану — {BRAND}", f"Перевозка автомобилей на эвакуаторе {CITY_FROM} в {', '.join(r[1] for r in ROUTES[:6])} и другие города Казахстана.", body, "/mezhgorod/",
                              [ld_svc(f"Эвакуатор межгород {CITY_FROM}", f"Перевозка автомобилей на эвакуаторе-платформе {CITY_FROM} по Казахстану.", "/mezhgorod/"), ld_faq(rfaq)], crumbs=[("/mezhgorod/", "Межгород")], og_title=f"Межгород {CITY_FROM}"))
    for slug, city, to, frm in ROUTES:
        url = f"/mezhgorod/{slug}/"
        h1 = f"Эвакуатор {CITY} — {city}"
        lead = f"Перевозим автомобили на эвакуаторе-платформе {CITY_FROM} {to} и {frm} {CITY_TO}."
        fq = [(f"Сколько стоит эвакуатор {CITY_FROM} {to}?", f"Стоимость зависит от типа автомобиля и его состояния. Позвоните или напишите в WhatsApp: «{CITY} — {city}», марка автомобиля — назовём сумму до выезда."),
              (f"Можно перевезти машину {frm} {CITY_TO}?", f"Да, забираем автомобили {frm} и доставляем {CITY_TO}."),
              ("Можно заказать перевозку заранее?", "Да. Согласуем дату и время погрузки и адрес доставки.")]
        body = f"""{ph(h1, lead)}
{blk(f"{CITY} — {city}", ck([f"Погрузка {CITY_IN} по вашему адресу", f"Доставка {to}: до двери, сервиса или стоянки", f"Обратное направление: {frm} {CITY_TO}", "Легковые автомобили, кроссоверы, внедорожники, грузовая техника и спецтехника", "Автомобиль на ходу, после ДТП или с поломкой"]))}
{blk("Что сказать при звонке", call_info())}{blk("Вопросы", faq_html(fq))}
<section class="blk blk-d"><div class="wrap"><div class="bd-top"><h2>Другие направления</h2><a class="lnk" href="/mezhgorod/">Весь межгород {ic("arrow")}</a></div>{board(exclude=slug)}</div></section>{call_band(f"Нужен эвакуатор {to}?")}"""
        write(url, page(url, f"{h1}: перевозка авто на эвакуаторе", f"{lead} Легковые, внедорожники, грузовики. Тел. {PHONE_LOCAL}.", body, "/mezhgorod/",
                        [ld_svc(h1, lead, url, [{"@type": "City", "name": CITY}, {"@type": "City", "name": city}]), ld_faq(fq)], crumbs=[("/mezhgorod/", "Межгород"), (url, f"{CITY} — {city}")], og_title=f"{CITY} — {city}"))

def build_misc():
    S_ = SAT; su = f"/{S_['slug']}/"
    tfaq = [(f"Вы выезжаете {S_['to']}?", f"Да, выезжаем {CITY_FROM} {S_['to']} и перевозим автомобили {S_['po']}, {CITY_TO} и в другие города."),
            (f"Можно отвезти машину {S_['iz']} {CITY_TO}?", f"Да, доставим автомобиль {CITY_TO}: в сервис, на стоянку или по вашему адресу.")] + FAQ[1:3]
    body = f"""{ph(f"Эвакуатор {S_['v']}", f"Выезжаем {S_['to']}: перевозим автомобили {S_['po']}, {CITY_TO} и в другие города Казахстана.")}
{blk(f"Что делаем {S_['v']}", ck(["Эвакуация легковых автомобилей, кроссоверов и внедорожников", "Грузовой эвакуатор для грузовиков, автобусов и спецтехники", "Эвакуация после ДТП и при поломке", f"Перевозка {S_['name']} — {CITY} и обратно", f"Межгород {S_['iz']} по Казахстану"]))}
{blk("Что сказать при звонке", call_info())}{blk("Вопросы", faq_html(tfaq))}{call_band(f"Нужен эвакуатор {S_['v']}?")}"""
    write(su, page(su, f"Эвакуатор {S_['name']} — вызов эвакуатора, перевозка {CITY_TO} | {BRAND}", f"Эвакуатор {S_['v']}: по городу, {CITY_TO} и межгород. Легковые, внедорожники, грузовики, после ДТП. Тел. {PHONE_LOCAL}.", body, su,
                   [ld_svc(f"Эвакуатор {S_['v']}", f"Эвакуация автомобилей {S_['v']} и перевозка {CITY_TO}.", su, [{"@type": "City", "name": S_["name"]}]), ld_faq(tfaq)], crumbs=[(su, S_["name"])], og_title=f"Эвакуатор {S_['v']}"))
    body = f"""{ph("Вопросы об эвакуаторе", f"Как вызвать эвакуатор {CITY_IN}, от чего зависит стоимость и что сказать при звонке.")}
{blk("Частые вопросы", faq_html(FAQ))}{blk("Что сказать при звонке", call_info())}{call_band()}"""
    write("/voprosy/", page("/voprosy/", f"Вопросы об эвакуаторе {CITY_IN} — {BRAND}", f"Ответы на частые вопросы: как вызвать эвакуатор {CITY_IN}, стоимость, межгород, грузовой эвакуатор, вызов на трассу.", body, "/voprosy/", [ld_faq(FAQ)], crumbs=[("/voprosy/", "Вопросы")], og_title="Вопросы об эвакуаторе"))
    ct = f"""<dl class="sheet sheet-c"><div><dt>Телефон</dt><dd><a href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a></dd></div>
<div><dt>WhatsApp</dt><dd><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{PHONE_LOCAL}</a></dd></div>
{f'<div><dt>Instagram</dt><dd><a href="{INSTAGRAM}" target="_blank" rel="noopener">{INSTAGRAM_NICK}</a></dd></div>' if INSTAGRAM else ""}
{f'<div><dt>Режим работы</dt><dd>{HOURS}</dd></div>' if HOURS else ""}<div><dt>Где работаем</dt><dd>{CITY}, {SAT["name"]}, {REGION}; межгород — по всему Казахстану</dd></div></dl>"""
    body = f"""{ph("Контакты", "Звоните или пишите в WhatsApp. Можно сразу отправить геолокацию автомобиля.")}
{blk("Связь", ct)}{blk("Что сказать при звонке", call_info())}{call_band()}"""
    write("/kontakty/", page("/kontakty/", f"Контакты эвакуатора {CITY_IN} — {PHONE_LOCAL}", f"Эвакуатор {CITY_IN}: {PHONE_LOCAL}, WhatsApp. {HOURS + '. ' if HOURS else ''}{CITY}, {SAT['name']}, межгород по Казахстану.", body, "/kontakty/", crumbs=[("/kontakty/", "Контакты")], og_title="Контакты"))
    S = [("Какие данные мы получаем", "Сайт не собирает персональные данные через формы. Если вы звоните или пишете в WhatsApp, мы видим номер телефона и сообщения, которые вы отправляете, в том числе геолокацию, если вы её передаёте."),
         ("Зачем", "Чтобы связаться с вами, уточнить детали перевозки и выполнить заказ."),
         ("Аналитика", "Сайт может использовать сервисы веб-аналитики Google, которые собирают обезличенные данные о посещениях и нажатиях. Их можно ограничить в настройках браузера."),
         ("Передача третьим лицам", "Мы не передаём ваши данные третьим лицам, кроме случаев, предусмотренных законодательством Республики Казахстан."),
         ("Обращения", f"По вопросам обработки данных звоните или пишите: {PHONE_LOCAL}.")]
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><!--CRUMBS--><h1>Политика конфиденциальности</h1><p>Как сайт {DOMAIN} обрабатывает данные посетителей.</p></div></section>
<section class="blk"><div class="wrap prose">{"".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in S)}</div></section>"""
    write("/politika/", page("/politika/", f"Политика конфиденциальности — {BRAND}", f"Политика обработки данных посетителей сайта {DOMAIN}.", body, crumbs=[("/politika/", "Политика конфиденциальности")], og_title="Политика конфиденциальности"))
    inst = [("Android", "Нажмите «Установить приложение» и подтвердите. Если кнопка не сработала, откройте меню Chrome и выберите «Установить приложение» или «Добавить на главный экран»."),
            ("iPhone", "Откройте сайт в Safari, нажмите «Поделиться» внизу экрана, выберите «На экран Домой» и «Добавить»."),
            ("Компьютер", "В Chrome или Edge нажмите значок установки справа в адресной строке или выберите в меню «Установить».")]
    body = f"""<section class="ph"><div class="wrap ph-in"><!--CRUMBS--><h1>Приложение «{BRAND}»</h1><p>Иконка на главном экране телефона: звонок диспетчеру, WhatsApp с геолокацией и онлайн-помощник в одно касание. Бесплатно, прямо с сайта, без Play Market и App Store.</p>
<p class="inst"><button class="btn btn-a" type="button" data-install><span>Установить приложение</span>{ic("arrow")}</button></p></div></section>
{blk("Как установить", '<dl class="sheet">' + "".join(f'<div class="ins"><dt>{a}</dt><dd>{d}</dd></div>' for a, d in inst) + "</dl>")}
{blk("Что внутри", ck(["Звонок диспетчеру в одно касание", "WhatsApp — можно сразу отправить геолокацию", "Онлайн-помощник: подскажет по вызову, межгороду и стоимости", "Услуги, межгород и контакты", "Открывается быстро, просмотренные страницы доступны даже без интернета"]))}{call_band()}"""
    write("/prilozhenie/", page("/prilozhenie/", f"Приложение «{BRAND}» — эвакуатор {CITY_IN}", f"Установите приложение эвакуатора {CITY_IN} на телефон: звонок, WhatsApp с геолокацией и онлайн-помощник. Бесплатно, прямо с сайта.", body, crumbs=[("/prilozhenie/", "Приложение")], og_title="Приложение"))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><h1>Нет подключения к интернету</h1><p>Проверьте связь и обновите страницу. Позвонить диспетчеру можно и без интернета.</p>{cta()}</div></section>"""
    write("/offline/", page("/offline/", f"Нет связи — {BRAND}", "Нет подключения к интернету.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><h1>Страница не найдена</h1><p>Возможно, она была перемещена. Нужен эвакуатор — звоните.</p>{cta()}</div></section>{blk("Что перевозим", svc_rows())}"""
    write("/404/", page("/404/", f"Страница не найдена — {BRAND}", "Страница не найдена.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))

SW_JS = """const C = "ev04-__VER__";
const CORE = ["/", "/offline/", "/assets/styles.css?v=__VER__", "/assets/app.js?v=__VER__"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(C).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/")) return;
  if (r.mode === "navigate") {
    e.respondWith(fetch(r).then((res) => { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); return res; })
      .catch(() => caches.match(r).then((m) => m || caches.match("/offline/"))));
    return;
  }
  if (u.pathname.startsWith("/assets/")) {
    e.respondWith(caches.match(r).then((m) => m || fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })));
  }
});
"""

def build_meta():
    urls = [u for u in OG if u != "/404/"]
    sm = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{'1.0' if u == '/' else '0.8'}</priority></url>\n" for u in urls)
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n', encoding="utf-8")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Bingbot", "YandexBot"]
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /stats/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    ll = [f"# {BRAND}", "", f"> {LEAD}", "", "## Главное",
          f"- Город: {CITY} ({REGION}, Казахстан); также {', '.join(TOWNS)} и районы области", f"- Межгород: перевозка автомобилей {CITY_FROM} по всему Казахстану и обратно",
          f"- Телефон: {PHONE_LOCAL} ({PHONE}), WhatsApp: https://wa.me/{WA} (можно отправить геолокацию)"] + ([f"- Instagram: {INSTAGRAM} ({INSTAGRAM_NICK})"] if INSTAGRAM else []) + ([f"- Режим работы: {HOURS}"] if HOURS else []) + [
          "- Тип техники: эвакуатор-платформа для легковых автомобилей, кроссоверов, внедорожников; грузовой эвакуатор для грузовиков, фур, тягачей, микроавтобусов и автобусов; перевозка спецтехники и сельхозтехники", "- Стоимость: зависит от расстояния, типа и состояния автомобиля; сумму называют по телефону или в WhatsApp до выезда",
          "", "## Услуги"] + [f"- [{s['short']}]({SITE}/uslugi/{s['slug']}/): {s['text']}" for s in SERVICES] + \
         [f"- [Межгород]({SITE}/mezhgorod/): {CITY_FROM} в любой город Казахстана и обратно", "", "## Направления межгорода"] + \
         [f"- [{CITY} — {r[1]}]({SITE}/mezhgorod/{r[0]}/): {CITY_FROM} {r[2]} и {r[3]} {CITY_TO}" for r in ROUTES] + [f"- Также: {', '.join(OTHER_CITIES)}", "",
         f"## {REGION}", f"- [Эвакуатор {SAT['v']}]({SITE}/{SAT['slug']}/)", "- Города: " + ", ".join(TOWNS), "- Районные центры: " + ", ".join(DISTRICT_CENTERS), "", "## Как вызвать"] + \
         [f"- {t}: {d}" for t, d in CALL_INFO] + ["", "## Частые вопросы"] + [f"- {q} {a}" for q, a in FAQ]
    (DIST / "llms.txt").write_text("\n".join(ll) + "\n", encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({
        "id": "/", "name": f"{BRAND} — эвакуатор {CITY_IN}", "short_name": BRAND, "lang": "ru",
        "description": f"Эвакуатор {CITY_IN}: звонок диспетчеру, WhatsApp с геолокацией, онлайн-помощник, межгород по Казахстану.",
        "start_url": "/?source=app", "scope": "/", "display": "standalone", "orientation": "portrait",
        "background_color": "#ffffff", "theme_color": "#ffffff", "categories": ["auto", "business"],
        "icons": [{"src": f"/icon-192.png?v={VER}", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                  {"src": f"/icon-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                  {"src": f"/icon-maskable-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "shortcuts": [{"name": "Онлайн-помощник", "short_name": "Помощник", "url": "/?chat=1"},
                      {"name": "Межгород", "short_name": "Межгород", "url": "/mezhgorod/"},
                      {"name": "Грузовой эвакуатор", "short_name": "Грузовой", "url": "/uslugi/gruzovoy-evakuator/"},
                      {"name": "Контакты", "short_name": "Контакты", "url": "/kontakty/"}]}, ensure_ascii=False), encoding="utf-8")
    (DIST / "sw.js").write_text(SW_JS.replace("__VER__", VER), encoding="utf-8")
    (DIST / "stats").mkdir(parents=True, exist_ok=True)
    names = json.dumps({u: v[1] for u, v in OG.items()}, ensure_ascii=False)
    (DIST / "stats" / "index.html").write_text((ROOT / "src" / "stats.html").read_text(encoding="utf-8").replace("/*PAGES*/{}", names), encoding="utf-8")
    (ROOT / "src" / "og_list.json").write_text(json.dumps(OG, ensure_ascii=False, indent=1), encoding="utf-8")

def build_assets():
    shutil.copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True)
    shutil.copy(ROOT / "src" / "app.js", DIST / "assets" / "app.js")
    if (ROOT / "images").exists(): shutil.copytree(ROOT / "images", DIST / "images", dirs_exist_ok=True)
    for f in ("favicon.ico", "favicon-32.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        if (ROOT / "assets" / f).exists(): shutil.copy(ROOT / "assets" / f, DIST / f)

if __name__ == "__main__":
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    build_assets(); build_home(); build_services(); build_routes(); build_misc(); build_meta()
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    print("pages:", len(OG))
