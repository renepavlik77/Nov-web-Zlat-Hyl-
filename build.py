#!/usr/bin/env python3
"""
Generátor statického webu BIO Resort Zlatý Hýľ.

ARCHITEKTÚRA (podľa dohodnutého plánu):
  Jedna doména, tri prehľadné sekcie namiesto pôvodných 4 oddelených domén
  (www.zlatyhyl.sk, biohotel.zlatyhyl.sk, farma.zlatyhyl.sk, biofarmpark.sk):
    /farma/        — BIO Farma & Penzión
    /hotel/        — BIO Hotel & Wellness
    /biofarmpark/  — BIO Farm Park
  Ellipse (rezervačný systém) ostáva zapojený len ako externý widget/odkaz,
  nie ako správca webu — pozri RESERVATION_*_URL nižšie.

VIACJAZYČNOSŤ (zámerne vypnutá pre túto fázu):
  content/*.json existuje pre viac jazykov (sk/en/de/hu/pl) z predchádzajúcej
  fázy, ale generuje sa len ACTIVE_LANGS (teraz iba "sk"), priamo na koreňové
  URL bez jazykového prefixu — presne podľa dohodnutej štruktúry. Až bude
  celý web hotový, pridáme ďalšie jazyky ako samostatnú fázu (predpokladaný
  vzor: sk zostáva na koreni, ostatné jazyky pôjdu pod /en/, /de/ atď.).

Spustenie: python3 build.py
Výstup: koreňové čisté SK URL (/, /farma/, /hotel/, /biofarmpark/, /o-nas/,
        /gastronomia/, /kontakt/, /ochrana-osobnych-udajov/), zdieľané /assets/,
        sitemap.xml, robots.txt.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(ROOT, "content")

# Kanonická (produkčná) doména webu — POZOR: nastav až v okamihu, keď web
# skutočne beží na tejto doméne. Do tej doby nech ukazuje na náhľadovú adresu
# (napr. GitHub Pages), aby canonical značky neklamali vyhľadávače.
BASE_URL = os.environ.get("SITE_BASE_URL", "https://renepavlik77.github.io/Nov-web-Zlat-Hyl-").rstrip("/")

# Kým beží len náhľad (SITE_BASE_URL nie je nastavené na skutočnú doménu),
# web je zámerne NEindexovateľný — inak by si Google mohol zapamätať túto
# náhľadovú adresu ako skutočnú stránku, čo by pri prechode na zlatyhyl.sk
# spôsobilo zmätok/duplicitný obsah. Prepne sa automaticky pri nastavení
# SITE_BASE_URL na ostrú doménu pri spustení naostro.
IS_STAGING = "SITE_BASE_URL" not in os.environ

DEFAULT_LANG = "sk"
ACTIVE_LANGS = ["sk"]  # zámerne len slovenčina pre túto fázu — pozri poznámku vyššie

NAV_PAGES = ["home", "about", "farm", "hotel", "farmpark", "gastro", "contact"]
ALL_PAGES = NAV_PAGES + ["gdpr"]

# Slovenské, SEO-čisté URL segmenty (priečinok s index.html vo vnútri).
# "home" nemá priečinok — je to koreňový index.html.
SLUGS = {
    "home": "",
    "about": "o-nas",
    "farm": "farma",
    "hotel": "hotel",
    "farmpark": "biofarmpark",
    "gastro": "gastronomia",
    "contact": "kontakt",
    "gdpr": "ochrana-osobnych-udajov",
}

# TODO — POTVRDIŤ presné rezervačné odkazy s prevádzkovateľom (systém Ellipse).
# Kým nie sú potvrdené, tlačidlá "Rezervovať" vedú na kontaktnú stránku (bezpečná
# voľba, aby hostia neboli omylom nasmerovaní na nesprávny/neoficiálny systém).
RESERVATION_FARM_URL = None
RESERVATION_HOTEL_URL = None

CONTACT_PHONES = ["+421911845006", "+421904777001"]
CONTACT_EMAIL = "info@zlatyhyl.sk"

# Potvrdené odkazy na sociálne siete. Instagram/Tripadvisor zatiaľ nepotvrdené —
# TODO: doplniť presné URL, kým nie sú isté, nezobrazujú sa (aby sme nesmerovali na zlý profil).
SOCIAL_FACEBOOK_URL = "https://www.facebook.com/biohotelwellnesszlatyhyl/"
SOCIAL_INSTAGRAM_URL = None
SOCIAL_TRIPADVISOR_URL = None

# Reálny, už nasadený GTM kontajner (potvrdený technickým auditom na
# biohotel.zlatyhyl.sk) — zjednocujeme ho naprieč celým novým webom namiesto
# fragmentovaného trackingu len na jednej subdoméne.
GTM_CONTAINER_ID = "GTM-TFXRBG9D"

# Existujúca GA4 property zo starého webu (rovnaké meracie ID, aby dáta o
# návštevnosti plynule pokračovali aj po prepnutí na nový web) — potvrdené
# používateľom priamo. POZOR: ak je GA4 nakonfigurované aj ako tag vnútri
# GTM kontajnera vyššie, over si, že sa nepočíta duplicitne.
GA4_MEASUREMENT_ID = "G-KXHGFTVLTN"

# Meta (Facebook/Instagram) Pixel — audit nenašiel žiadny nasadený. Pripravené
# miesto: len sem vlož reálne ID (napr. "123456789012345") a spusti python3 build.py —
# nikde inde v kóde sa nič meniť nemusí. Pixel sa načíta až po súhlase s cookies
# (rovnako ako GA4/GTM), aby to bolo v súlade s GDPR/ePrivacy.
META_PIXEL_ID = None

# Google Ads — konverzné meranie. Pripravené miesto: len sem vlož reálne ID
# konverzie vo formáte "AW-XXXXXXXXX" (nájdeš ho v Google Ads pod Nástroje →
# Konverzie) a spusti python3 build.py. Zdieľa už načítaný gtag.js z GA4, takže
# sa nič iné meniť nemusí.
GOOGLE_ADS_ID = None

# Jednoduchá vlastná kresba vtáka (hýľ) v štýle loga zo screenshotov — priama
# aproximácia, NIE kópia skutočného loga (to nemáme k dispozícii ako súbor).
BIRD_SVG = """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M14 40c4-14 16-24 30-22-3 2-5 5-5 9 6 1 10 5 11 10-3-1-6-1-8 1 2 5 1 11-3 15-3-6-9-9-15-9-7 0-13 3-16 8 0-5 2-9 6-12z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>
  <circle cx="36" cy="24" r="1.6" fill="currentColor"/>
</svg>"""

# Pevná spodná akčná lišta — podľa reálneho vzoru zo screenshotov (4 rýchle akcie).
# Tretia hodnota je názov GA4 udalosti, ktorá sa odošle pri kliknutí.
ACTION_BAR_ITEMS = [
    ("📅", "cta_book", "reserve_click"),
    ("🌺", "cta_wellness_short", "reserve_click"),
    ("🎁", "cta_gift_short", "gift_click"),
    ("✉️", "cta_contact_short", "contact_click"),
]


def load_languages():
    langs = {}
    for fname in sorted(os.listdir(CONTENT_DIR)):
        if not fname.endswith(".json"):
            continue
        code = fname[:-5]
        with open(os.path.join(CONTENT_DIR, fname), encoding="utf-8") as f:
            langs[code] = json.load(f)
    if DEFAULT_LANG not in langs:
        sys.exit(f"Chýba content/{DEFAULT_LANG}.json — základný jazyk musí existovať.")
    return langs


def flatten_keys(d, prefix=""):
    keys = set()
    if isinstance(d, dict):
        for k, v in d.items():
            keys |= flatten_keys(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(d, list):
        for i, v in enumerate(d):
            keys |= flatten_keys(v, f"{prefix}[{i}]")
    else:
        keys.add(prefix)
    return keys


def validate_parity(langs):
    base_keys = flatten_keys(langs[DEFAULT_LANG]["pages"])
    ok = True
    for code, data in langs.items():
        if code == DEFAULT_LANG:
            continue
        keys = flatten_keys(data["pages"])
        missing = base_keys - keys
        if missing:
            print(f"[{code}] (neaktívny jazyk, len na neskôr) chýba {len(missing)} kľúčov oproti {DEFAULT_LANG}.json — bude treba doplniť pred aktiváciou.")
    print(f"OK — aktívny obsah ({DEFAULT_LANG}.json) je konzistentný.")
    return ok


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def link(current_page, target_page):
    """Relatívny odkaz na target_page zo stránky current_page (oba sú kľúče stránok)."""
    if target_page == "home":
        return "./" if current_page == "home" else "../"
    tail = f"{SLUGS[target_page]}/"
    return tail if current_page == "home" else f"../{tail}"


def assets_prefix(page):
    return "" if page == "home" else "../"


def url_for(page):
    if page == "home":
        return f"{BASE_URL}/"
    return f"{BASE_URL}/{SLUGS[page]}/"


def render_head(page, c):
    p = c["pages"][page]
    title = esc(p["title"])
    desc = esc(p["description"])
    canonical = url_for(page)
    ap = assets_prefix(page)
    robots_meta = '<meta name="robots" content="noindex, nofollow">\n' if IS_STAGING else ""
    return f"""<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots_meta}<link rel="canonical" href="{canonical}">
<link rel="icon" href="{ap}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{c['html_lang']}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Cormorant+Garamond:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{ap}assets/css/style.css">"""


def render_consent_and_gtm_head():
    """Google Consent Mode v2 — predvolené hodnoty MUSIA bežať pred GA4 aj GTM
    skriptom, inak tagy (GA4, Ads...) consent signály neuvidia."""
    ads_config = f"gtag('config', '{GOOGLE_ADS_ID}');" if GOOGLE_ADS_ID else "// Google Ads: doplň GOOGLE_ADS_ID v build.py, potom sem automaticky pribudne gtag('config', ...)"
    meta_pixel_id_js = META_PIXEL_ID or ""
    return f"""<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('consent', 'default', {{
  'ad_storage': 'denied',
  'ad_user_data': 'denied',
  'ad_personalization': 'denied',
  'analytics_storage': 'denied',
  'wait_for_update': 500
}});
window.__META_PIXEL_ID__ = "{meta_pixel_id_js}";
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_MEASUREMENT_ID}"></script>
<script>
gtag('js', new Date());
gtag('config', '{GA4_MEASUREMENT_ID}');
{ads_config}
</script>
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start': new Date().getTime(), event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_CONTAINER_ID}');</script>"""


def render_gtm_noscript():
    return (f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_CONTAINER_ID}" '
            f'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>')


def render_header(page, c):
    nav = c["nav"]
    links = []
    for key in NAV_PAGES:
        active = ' aria-current="page"' if key == page else ""
        links.append(f'<li><a href="{link(page, key)}"{active}>{esc(nav[key])}</a></li>')
    return f"""<header class="site-header">
  <div class="header-inner">
    <button class="menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="main-nav">
      <span class="bars"><span></span><span></span><span></span></span>
      <span>Menu</span>
    </button>
    <a href="{link(page, 'home')}" class="brand-icon" aria-label="BIO Resort Zlatý Hýľ">{BIRD_SVG}</a>
  </div>
  <nav class="main-nav" id="main-nav">
    <button class="nav-close" aria-label="Zavrieť menu">&times;</button>
    <ul>
      {''.join(links)}
    </ul>
  </nav>
</header>"""


def render_action_bar(page, c):
    items = []
    for icon, key, track_event in ACTION_BAR_ITEMS:
        items.append(
            f'<a href="{link(page, "contact")}" data-track="{track_event}" data-track-location="action_bar">'
            f'<span class="action-icon">{icon}</span><span>{esc(c[key])}</span></a>'
        )
    return f'<div class="action-bar">{"".join(items)}</div>'


def render_footer(page, c):
    f = c["footer"]
    nav = c["nav"]
    phone_links = "".join(
        f'<li><a href="tel:{p}" data-track="phone_click" data-track-location="footer" data-track-value="{p}">{p}</a></li>'
        for p in CONTACT_PHONES
    )
    social_links = []
    if SOCIAL_FACEBOOK_URL:
        social_links.append(f'<a href="{SOCIAL_FACEBOOK_URL}" target="_blank" rel="noopener">{esc(f["social_facebook"])}</a>')
    if SOCIAL_INSTAGRAM_URL:
        social_links.append(f'<a href="{SOCIAL_INSTAGRAM_URL}" target="_blank" rel="noopener">{esc(f["social_instagram"])}</a>')
    if SOCIAL_TRIPADVISOR_URL:
        social_links.append(f'<a href="{SOCIAL_TRIPADVISOR_URL}" target="_blank" rel="noopener">{esc(f["social_tripadvisor"])}</a>')
    social_html = ""
    if social_links:
        social_html = f'<p style="margin-top:0.8rem;">{esc(f["social_heading"])}: {" · ".join(social_links)}</p>'
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <a href="{link(page, 'home')}" class="footer-brand-link"><span class="footer-brand-icon">{BIRD_SVG}</span><span>Zlatý Hýľ<br><small>Bio Resort</small></span></a>
        <p>{esc(f['tagline'])}</p>
        {social_html}
      </div>
      <div>
        <h4>{esc(f['nav_heading'])}</h4>
        <ul>
          <li><a href="{link(page, 'home')}">{esc(nav['home'])}</a></li>
          <li><a href="{link(page, 'about')}">{esc(nav['about'])}</a></li>
          <li><a href="{link(page, 'gastro')}">{esc(nav['gastro'])}</a></li>
          <li><a href="{link(page, 'contact')}">{esc(nav['contact'])}</a></li>
        </ul>
      </div>
      <div>
        <h4>{esc(f['stay_heading'])}</h4>
        <ul>
          <li><a href="{link(page, 'farm')}">{esc(nav['farm'])}</a></li>
          <li><a href="{link(page, 'hotel')}">{esc(nav['hotel'])}</a></li>
          <li><a href="{link(page, 'farmpark')}">{esc(nav['farmpark'])}</a></li>
          <li><a href="{link(page, 'contact')}">{esc(f['reservation'])}</a></li>
        </ul>
      </div>
      <div>
        <h4>{esc(f['contact_heading'])}</h4>
        <ul>
          <li><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></li>
          {phone_links}
          <li>{esc(f['address'])}</li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; <span class="current-year"></span> {esc(f['copyright_suffix'])}</span>
      <span><a href="{link(page, 'gdpr')}">{esc(f['privacy'])}</a> · {esc(f['official_label'])} <a href="https://www.zlatyhyl.sk" target="_blank" rel="noopener">zlatyhyl.sk</a></span>
    </div>
  </div>
</footer>"""


def render_cookie_banner(c):
    f = c["footer"]
    return f"""<div class="cookie-banner" id="cookie-banner" hidden>
  <div class="cookie-banner-inner">
    <p>{esc(f.get('cookie_text', 'Používame súbory cookie na meranie návštevnosti a zlepšovanie webu.'))}</p>
    <div class="cookie-actions">
      <button type="button" class="btn btn-outline" id="cookie-reject">{esc(f.get('cookie_reject', 'Odmietnuť'))}</button>
      <button type="button" class="btn btn-solid" id="cookie-accept">{esc(f.get('cookie_accept', 'Prijať'))}</button>
    </div>
  </div>
</div>"""


def wrap_page(page, c, body, jsonld=""):
    head = render_head(page, c)
    header = render_header(page, c)
    footer = render_footer(page, c)
    action_bar = render_action_bar(page, c)
    cookie_banner = render_cookie_banner(c)
    notice = esc(c["notice_banner"])
    ap = assets_prefix(page)
    return f"""<!DOCTYPE html>
<html lang="{c['html_lang']}">
<head>
{head}
{render_consent_and_gtm_head()}
{jsonld}</head>
<body>
{render_gtm_noscript()}
<a href="#main-content" class="skip-link">Preskočiť na obsah</a>

<div class="notice-banner">{notice} <a href="https://www.zlatyhyl.sk" target="_blank" rel="noopener">zlatyhyl.sk</a></div>

{header}

<main id="main-content">
{body}
</main>

{footer}

{cookie_banner}

{action_bar}

<script src="{ap}assets/js/main.js"></script>
<script src="{ap}assets/js/consent.js"></script>
</body>
</html>
"""


def cards_grid(items, cols=3):
    out = [f'<div class="grid grid-{cols}">']
    for it in items:
        icon = f'<div class="icon">{it["icon"]}</div>' if "icon" in it else ""
        text = f'<p>{esc(it["text"])}</p>' if "text" in it else ""
        title = f'<h3>{esc(it["title"])}</h3>' if "title" in it else ""
        out.append(f'<div class="card">{icon}{title}{text}</div>')
    out.append("</div>")
    return "\n".join(out)


def tags(items):
    return '<div class="tag-list">' + "".join(f'<span class="tag">{esc(t)}</span>' for t in items) + "</div>"


def render_home(c):
    page = "home"
    p = c["pages"]["home"]
    stats = "".join(
        f'<div class="stat"><div class="num">{esc(s["num"])}</div><div class="label">{esc(s["label"])}</div></div>'
        for s in p["stats"]
    )
    body = f"""<section class="hero">
  <div class="hero-inner">
    <div class="brand-wordmark">
      {BIRD_SVG}
      <p class="name">Zlatý Hýľ</p>
      <p class="sub">Bio Resort</p>
    </div>
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="{link(page, 'hotel')}" class="btn btn-gold">{esc(p['cta_hotel'])}</a>
      <a href="{link(page, 'farm')}" class="btn btn-outline">{esc(p['cta_farm'])}</a>
      <a href="{link(page, 'farmpark')}" class="btn btn-outline">{esc(p['cta_farmpark'])}</a>
    </div>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['section1_eyebrow'])}</span>
      <h2>{esc(p['section1_h2'])}</h2>
      <p>{esc(p['section1_p'])}</p>
    </div>
    <div class="grid grid-3">
      <div class="property-card">
        <div class="property-body">
          <h3>{esc(p['hotel_card_title'])}</h3>
          <p>{esc(p['hotel_card_text'])}</p>
          {tags(p['hotel_tags'])}
          <a href="{link(page, 'hotel')}" class="btn btn-gold">Vstúpiť</a>
        </div>
        <div class="property-photo media-hotel"></div>
      </div>
      <div class="property-card">
        <div class="property-body">
          <h3>{esc(p['farm_card_title'])}</h3>
          <p>{esc(p['farm_card_text'])}</p>
          {tags(p['farm_tags'])}
          <a href="{link(page, 'farm')}" class="btn btn-gold">Vstúpiť</a>
        </div>
        <div class="property-photo media-farm"></div>
      </div>
      <div class="property-card">
        <div class="property-body">
          <h3>{esc(p['farmpark_card_title'])}</h3>
          <p>{esc(p['farmpark_card_text'])}</p>
          {tags(p['farmpark_tags'])}
          <a href="{link(page, 'farmpark')}" class="btn btn-gold">Vstúpiť</a>
        </div>
        <div class="property-photo media-farmpark"></div>
      </div>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="stats">{stats}</div>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['why_eyebrow'])}</span>
      <h2>{esc(p['why_h2'])}</h2>
    </div>
    {cards_grid(p['why_cards'], 3)}
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="quote-block"><p>„{esc(p['quote'])}“</p></div>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['locations_eyebrow'])}</span>
      <h2>{esc(p['locations_h2'])}</h2>
    </div>
    <div class="grid grid-3">
      <div class="card">
        <h3>{esc(p['loc_hotel_title'])}</h3>
        <p class="detail">{esc(p['loc_hotel_address'])}</p>
        <p>{esc(p['loc_hotel_note'])}</p>
        <a href="{link(page, 'hotel')}">{esc(p['loc_link'])}</a>
      </div>
      <div class="card">
        <h3>{esc(p['loc_farm_title'])}</h3>
        <p class="detail">{esc(p['loc_farm_address'])}</p>
        <p>{esc(p['loc_farm_note'])}</p>
        <a href="{link(page, 'farm')}">{esc(p['loc_link'])}</a>
      </div>
      <div class="card">
        <h3>{esc(p['loc_farmpark_title'])}</h3>
        <p class="detail">{esc(p['loc_farmpark_address'])}</p>
        <p>{esc(p['loc_farmpark_note'])}</p>
        <a href="{link(page, 'farmpark')}">{esc(p['loc_link'])}</a>
      </div>
    </div>
  </div>
</section>"""
    return body


def render_about(c):
    page = "about"
    p = c["pages"]["about"]
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
  </div>
</section>

<section>
  <div class="container">
    <div class="grid grid-2">
      <div>
        <h2>{esc(p['col1_h2'])}</h2>
        <p>{esc(p['col1_p1'])}</p>
        <p>{esc(p['col1_p2'])}</p>
      </div>
      <div>
        <h2>{esc(p['col2_h2'])}</h2>
        <p>{esc(p['col2_p1'])}</p>
        <p>{esc(p['col2_p2'])}</p>
      </div>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['values_eyebrow'])}</span>
      <h2>{esc(p['values_h2'])}</h2>
    </div>
    {cards_grid(p['values'], 3)}
  </div>
</section>

<section>
  <div class="container">
    <div class="quote-block"><p>„{esc(p['quote'])}“</p></div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['cta_eyebrow'])}</span>
      <h2>{esc(p['cta_h2'])}</h2>
      <p>{esc(p['cta_p'])}</p>
    </div>
    <div class="hero-actions" style="justify-content:center;margin-top:0;">
      <a href="{link(page, 'hotel')}" class="btn btn-solid">{esc(p['cta_hotel'])}</a>
      <a href="{link(page, 'farm')}" class="btn btn-solid">{esc(p['cta_farm'])}</a>
      <a href="{link(page, 'farmpark')}" class="btn btn-solid">{esc(p['cta_farmpark'])}</a>
    </div>
  </div>
</section>"""
    return body


def render_farm(c):
    page = "farm"
    p = c["pages"]["farm"]
    rows = "".join(f'<tr><td>{esc(r["service"])}</td><td>{esc(r["price"])}</td></tr>' for r in p["price_rows"])
    book_href = RESERVATION_FARM_URL or link(page, "contact")
    book_target = ' target="_blank" rel="noopener"' if RESERVATION_FARM_URL else ""
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="{link(page, 'about')}" class="btn btn-outline">{esc(p['cta_more'])}</a>
      <a href="{book_href}" class="btn btn-gold"{book_target} data-track="reserve_click" data-track-location="farm_hero">{esc(p['cta_book'])}</a>
    </div>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <h2>{esc(p['intro_h2'])}</h2>
      <p>{esc(p['intro_p'])}</p>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['pricing_eyebrow'])}</span>
      <h2>{esc(p['pricing_h2'])}</h2>
      <p>{esc(p['pricing_p'])}</p>
    </div>
    <table class="price-table"><thead><tr><th>&nbsp;</th><th>&nbsp;</th></tr></thead><tbody>{rows}</tbody></table>
    <p class="form-note" style="margin-top:1rem;">{esc(p['price_note'])}</p>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['amenities_eyebrow'])}</span>
      <h2>{esc(p['amenities_h2'])}</h2>
    </div>
    {cards_grid(p['amenities'], 3)}
  </div>
</section>

<section>
  <div class="container">
    <div class="quote-block"><p>„{esc(p['quote'])}“</p></div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['more_eyebrow'])}</span>
      <h2>{esc(p['more_h2'])}</h2>
      <p>{esc(p['more_p'])}</p>
    </div>
    <div class="hero-actions" style="justify-content:center;margin-top:0;">
      <a href="{link(page, 'hotel')}" class="btn btn-solid">{esc(p['cta_hotel'])}</a>
      <a href="{link(page, 'contact')}" class="btn btn-outline">{esc(p['cta_contact'])}</a>
    </div>
  </div>
</section>"""
    jsonld = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "LodgingBusiness",
  "name": "BIO Farma & Penzión Zlatý Hýľ",
  "address": {{"@type": "PostalAddress", "streetAddress": "Nováčany 145", "addressRegion": "Košice-okolie", "addressCountry": "SK"}},
  "telephone": "{CONTACT_PHONES[0]}",
  "email": "{CONTACT_EMAIL}",
  "url": "{url_for('farm')}",
  "priceRange": "€€"
}}
</script>
"""
    return body, jsonld


def render_hotel(c):
    page = "hotel"
    p = c["pages"]["hotel"]
    wellness = "".join(f'<div class="card"><div class="icon">{w["icon"]}</div><h3>{esc(w["title"])}</h3></div>' for w in p["wellness_cards"])
    book_href = RESERVATION_HOTEL_URL or link(page, "contact")
    book_target = ' target="_blank" rel="noopener"' if RESERVATION_HOTEL_URL else ""
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="{book_href}" class="btn btn-gold"{book_target} data-track="reserve_click" data-track-location="hotel_hero">{esc(p['cta_book'])}</a>
      <a href="{link(page, 'contact')}" class="btn btn-outline" data-track="reserve_click" data-track-location="hotel_hero_wellness">{esc(p['cta_wellness'])}</a>
      <a href="{link(page, 'contact')}" class="btn btn-outline" data-track="gift_click" data-track-location="hotel_hero">{esc(p['cta_gift'])}</a>
    </div>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['stay_eyebrow'])}</span>
      <h2>{esc(p['stay_h2'])}</h2>
      <p>{esc(p['stay_p'])}</p>
    </div>
    {cards_grid(p['stay_cards'], 3)}
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['wellness_eyebrow'])}</span>
      <h2>{esc(p['wellness_h2'])}</h2>
      <p>{esc(p['wellness_p'])}</p>
    </div>
    <div class="grid grid-4">{wellness}</div>
    <p style="text-align:center;margin-top:1.5rem;">{esc(p['wellness_note'])}</p>
  </div>
</section>

<section>
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['gastro_eyebrow'])}</span>
      <h2>{esc(p['gastro_h2'])}</h2>
      <p>{esc(p['gastro_p1'])}</p>
      <p>{esc(p['gastro_p2'])}</p>
      <a href="{link(page, 'gastro')}" class="btn btn-solid">{esc(p['gastro_cta'])}</a>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="quote-block"><p>„{esc(p['quote'])}“</p></div>
  </div>
</section>"""
    jsonld = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "LodgingBusiness",
  "name": "BIO Hotel & Wellness Zlatý Hýľ",
  "address": {{"@type": "PostalAddress", "streetAddress": "Hýľov 157", "addressRegion": "Košice-okolie", "addressCountry": "SK"}},
  "telephone": "{CONTACT_PHONES[1]}",
  "email": "{CONTACT_EMAIL}",
  "url": "{url_for('hotel')}",
  "priceRange": "€€€",
  "amenityFeature": [
    {{"@type": "LocationFeatureSpecification", "name": "Wellness & Spa", "value": true}},
    {{"@type": "LocationFeatureSpecification", "name": "Indoor Pool", "value": true}}
  ]
}}
</script>
"""
    return body, jsonld


def render_farmpark(c):
    page = "farmpark"
    p = c["pages"]["farmpark"]
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="{link(page, 'contact')}" class="btn btn-gold">{esc(p['cta_contact'])}</a>
    </div>
  </div>
</section>"""
    return body


def render_gastro(c):
    page = "gastro"
    p = c["pages"]["gastro"]
    cards = "".join(
        f'<div class="property-card"><div class="property-media media-gastro">{esc(cd["title"])}</div>'
        f'<div class="property-body"><h3>{esc(cd["title"])}</h3><p>{esc(cd["text"])}</p></div></div>'
        for cd in p["cards"]
    )
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
  </div>
</section>

<section>
  <div class="container">
    <div class="grid grid-3">{cards}</div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['farm_eyebrow'])}</span>
      <h2>{esc(p['farm_h2'])}</h2>
      <p>{esc(p['farm_p'])}</p>
    </div>
  </div>
</section>

<section>
  <div class="container">
    <div class="quote-block"><p>„{esc(p['quote'])}“</p></div>
  </div>
</section>

<section class="section-alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow-dark">{esc(p['info_eyebrow'])}</span>
      <h2>{esc(p['info_h2'])}</h2>
      <p>{esc(p['info_p'])}</p>
      <a href="{link(page, 'contact')}" class="btn btn-solid">{esc(p['info_cta'])}</a>
    </div>
  </div>
</section>"""
    return body


def render_contact(c):
    p = c["pages"]["contact"]
    options = "".join(f'<option>{esc(o)}</option>' for o in p["form_interest_options"])
    phones_html = "<br>".join(
        f'<a href="tel:{ph}" data-track="phone_click" data-track-location="contact_page" data-track-value="{ph}">{ph}</a>'
        for ph in CONTACT_PHONES
    )
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
  </div>
</section>

<section>
  <div class="container">
    <div class="contact-grid">
      <div>
        <div class="contact-card"><h3>{esc(p['card_farm_title'])}</h3><p class="detail">{esc(p['card_farm_address'])}</p></div>
        <div class="contact-card"><h3>{esc(p['card_hotel_title'])}</h3><p class="detail">{esc(p['card_hotel_address'])}</p></div>
        <div class="contact-card"><h3>{esc(p['card_phone_title'])}</h3><p class="detail">{phones_html}</p></div>
        <div class="contact-card"><h3>{esc(p['card_email_title'])}</h3><p class="detail"><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p></div>
        <div class="map-embed">
          <iframe title="Map" src="https://www.openstreetmap.org/export/embed.html?bbox=20.9%2C48.55%2C21.3%2C48.85&amp;layer=mapnik" loading="lazy"></iframe>
        </div>
      </div>
      <div>
        <form class="contact-form" action="mailto:{CONTACT_EMAIL}" method="post" enctype="text/plain">
          <div class="form-row">
            <div><label for="name">{esc(p['form_name'])}</label><input type="text" id="name" name="name" required></div>
            <div><label for="email">{esc(p['form_email'])}</label><input type="email" id="email" name="email" required></div>
          </div>
          <div class="form-row">
            <div><label for="phone">{esc(p['form_phone'])}</label><input type="tel" id="phone" name="phone"></div>
            <div><label for="property">{esc(p['form_interest'])}</label><select id="property" name="property">{options}</select></div>
          </div>
          <div><label for="message">{esc(p['form_message'])}</label><textarea id="message" name="message" rows="5" required></textarea></div>
          <button type="submit" class="btn btn-solid" style="justify-self:start;">{esc(p['form_submit'])}</button>
          <p class="form-note form-success" style="display:none;color:var(--gold-500);">{esc(p['form_success'])}</p>
          <p class="form-note">{esc(p['form_note'])}</p>
        </form>
      </div>
    </div>
  </div>
</section>"""
    return body


def render_gdpr(c):
    p = c["pages"]["gdpr"]
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
  </div>
</section>

<section>
  <div class="container">
    <div class="grid grid-2">
      <div>
        <h2>{esc(p['col1_h2'])}</h2>
        <p>{esc(p['col1_p1'])}</p>
        <p>{esc(p['col1_p2'])}</p>
      </div>
      <div>
        <h2>{esc(p['col2_h2'])}</h2>
        <p>{esc(p['col2_p1'])}</p>
        <p>{esc(p['col2_p2'])}</p>
      </div>
    </div>
  </div>
</section>"""
    return body


RENDERERS_SIMPLE = {
    "home": render_home,
    "about": render_about,
    "farmpark": render_farmpark,
    "gastro": render_gastro,
    "contact": render_contact,
    "gdpr": render_gdpr,
}
RENDERERS_WITH_JSONLD = {
    "farm": render_farm,
    "hotel": render_hotel,
}


def build_sitemap():
    urls = []
    for page in ALL_PAGES:
        urls.append(f"  <url>\n    <loc>{url_for(page)}</loc>\n  </url>")
    body = "\n".join(urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
"""


def build_robots():
    if IS_STAGING:
        return """User-agent: *
Disallow: /
"""
    return f"""User-agent: *
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""


def build_404(c):
    """GitHub Pages automaticky použije /404.html pre neexistujúce adresy.
    Žije v koreni (rovnaká hĺbka ako 'home'), preto použije jeho odkazy."""
    page = "home"
    robots_meta = '<meta name="robots" content="noindex, nofollow">\n' if IS_STAGING else ""
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">Chyba 404</span>
    <h1>Táto stránka neexistuje</h1>
    <p class="lead">Adresa, ktorú hľadáte, sa nenašla — možno bola presunutá alebo preklep v odkaze.</p>
    <div class="hero-actions">
      <a href="{link(page, 'home')}" class="btn btn-gold">Späť na domovskú stránku</a>
      <a href="{link(page, 'contact')}" class="btn btn-outline">Kontaktovať nás</a>
    </div>
  </div>
</section>"""
    header = render_header(page, c)
    footer = render_footer(page, c)
    action_bar = render_action_bar(page, c)
    cookie_banner = render_cookie_banner(c)
    notice = esc(c["notice_banner"])
    return f"""<!DOCTYPE html>
<html lang="{c['html_lang']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Stránka nenájdená (404) — BIO Resort Zlatý Hýľ</title>
{robots_meta}<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Cormorant+Garamond:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
{render_consent_and_gtm_head()}
</head>
<body>
{render_gtm_noscript()}
<a href="#main-content" class="skip-link">Preskočiť na obsah</a>
<div class="notice-banner">{notice} <a href="https://www.zlatyhyl.sk" target="_blank" rel="noopener">zlatyhyl.sk</a></div>
{header}
<main id="main-content">
{body}
</main>
{footer}
{cookie_banner}
{action_bar}
<script src="assets/js/main.js"></script>
<script src="assets/js/consent.js"></script>
</body>
</html>
"""


def out_dir_for(page):
    if page == "home":
        return ROOT
    return os.path.join(ROOT, SLUGS[page])


def main():
    langs = load_languages()
    validate_parity(langs)
    c = langs[DEFAULT_LANG]

    for page, fn in RENDERERS_SIMPLE.items():
        body = fn(c)
        html = wrap_page(page, c, body)
        d = out_dir_for(page)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)

    for page, fn in RENDERERS_WITH_JSONLD.items():
        body, jsonld = fn(c)
        html = wrap_page(page, c, body, jsonld)
        d = out_dir_for(page)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)

    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
        f.write(build_404(c))

    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(build_sitemap())

    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(build_robots())

    print(f"Hotovo: {len(ALL_PAGES)} stránok (jazyk: {DEFAULT_LANG}) + sitemap.xml + robots.txt")


if __name__ == "__main__":
    main()
