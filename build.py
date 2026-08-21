#!/usr/bin/env python3
"""
Generátor statického viacjazyčného webu BIO Resort Zlatý Hýľ.

Ako pridať nový jazyk (napr. čínštinu, japončinu, čokoľvek):
  1. Skopíruj content/en.json na content/<kód_jazyka>.json (napr. content/zh.json).
  2. Presne v rovnakej štruktúre kľúčov preval hodnoty do nového jazyka.
  3. Spusti: python3 build.py
  Skript automaticky nájde nový súbor, overí, že mu nechýbajú žiadne kľúče
  oproti slovenčine, vygeneruje stránky a pridá jazyk do prepínača aj do sitemap.xml.

Spustenie: python3 build.py
Výstup: /sk/, /en/, /de/, /hu/, /pl/ (podľa obsahu content/), zdieľané /assets/,
        koreňový index.html (presmerovanie podľa jazyka prehliadača),
        sitemap.xml, robots.txt.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(ROOT, "content")

# Kanonická (produkčná) doména webu — POZOR: nastav až v okamihu, keď web
# skutočne beží na tejto doméne. Do tej doby nech ukazuje na náhľadovú adresu
# (napr. GitHub Pages), aby canonical/hreflang značky neklamali vyhľadávače.
BASE_URL = os.environ.get("SITE_BASE_URL", "https://renepavlik77.github.io/Nov-web-Zlat-Hyl-").rstrip("/")

DEFAULT_LANG = "sk"
LANG_ORDER = ["sk", "en", "de", "hu", "pl"]  # preferované poradie v prepínači; ostatné jazyky sa doplnia abecedne

NAV_PAGES = ["home", "about", "farm", "hotel", "gastro", "contact"]
ALL_PAGES = NAV_PAGES + ["gdpr"]

SLUGS = {
    "home": "index",
    "about": "about",
    "farm": "farm",
    "hotel": "hotel",
    "gastro": "gastronomy",
    "contact": "contact",
    "gdpr": "privacy",
}

# TODO — POTVRDIŤ presné rezervačné odkazy s prevádzkovateľom.
# Kým nie sú potvrdené, tlačidlá "Rezervovať" vedú na kontaktnú stránku (bezpečná voľba,
# aby hostia neboli omylom nasmerovaní na nesprávny/neoficiálny rezervačný systém).
RESERVATION_FARM_URL = None    # napr. "https://farma.zlatyhyl.sk/"
RESERVATION_HOTEL_URL = None   # napr. priamy rezervačný systém hotela

CONTACT_PHONES = ["+421911845006", "+421904777001"]
CONTACT_EMAIL = "info@zlatyhyl.sk"

# Potvrdené odkazy na sociálne siete. Instagram/Tripadvisor zatiaľ nepotvrdené —
# TODO: doplniť presné URL, kým nie sú isté, nezobrazujú sa (aby sme nesmerovali na zlý profil).
SOCIAL_FACEBOOK_URL = "https://www.facebook.com/biohotelwellnesszlatyhyl/"
SOCIAL_INSTAGRAM_URL = None
SOCIAL_TRIPADVISOR_URL = None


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
    ordered = [c for c in LANG_ORDER if c in langs]
    ordered += [c for c in sorted(langs) if c not in ordered]
    return ordered, langs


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
        extra = keys - base_keys
        if missing or extra:
            ok = False
            print(f"[{code}] nesúlad oproti {DEFAULT_LANG}.json:")
            if missing:
                print(f"  chýba ({len(missing)}): {sorted(missing)[:5]}{' ...' if len(missing) > 5 else ''}")
            if extra:
                print(f"  navyše ({len(extra)}): {sorted(extra)[:5]}{' ...' if len(extra) > 5 else ''}")
    if ok:
        print(f"OK — všetky jazyky majú rovnakú štruktúru kľúčov ako {DEFAULT_LANG}.json.")
    return ok


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def url_for(lang, page):
    return f"{BASE_URL}/{lang}/{SLUGS[page]}.html"


def render_head(lang, page, c, langs_order, langs):
    p = c["pages"][page]
    title = esc(p["title"])
    desc = esc(p["description"])
    canonical = url_for(lang, page)
    alt_links = "\n".join(
        f'  <link rel="alternate" hreflang="{langs[l]["html_lang"]}" href="{url_for(l, page)}">'
        for l in langs_order
    )
    alt_links += f'\n  <link rel="alternate" hreflang="x-default" href="{url_for(DEFAULT_LANG, page)}">'
    return f"""<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
{alt_links}
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{c['html_lang']}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="stylesheet" href="../assets/css/style.css">"""


def render_lang_switcher(lang, page, langs_order, langs):
    items = []
    for l in langs_order:
        active = ' aria-current="true"' if l == lang else ""
        items.append(f'<a href="../{l}/{SLUGS[page]}.html"{active}>{esc(langs[l]["lang_name"])}</a>')
    return '<div class="lang-switch">' + "".join(items) + "</div>"


def render_header(lang, page, c, langs_order, langs):
    nav = c["nav"]
    links = []
    for key in NAV_PAGES:
        active = ' aria-current="page"' if key == page else ""
        links.append(f'<li><a href="{SLUGS[key]}.html"{active}>{esc(nav[key])}</a></li>')
    return f"""<header class="site-header">
  <div class="header-inner">
    <a href="index.html" class="brand">
      <span class="brand-mark">ZH</span>
      <span>BIO Resort<br><small>ZLATÝ HÝĽ</small></span>
    </a>
    <button class="nav-toggle" aria-label="Menu" aria-expanded="false">☰</button>
    <nav class="main-nav">
      <ul>
        {''.join(links)}
      </ul>
      {render_lang_switcher(lang, page, langs_order, langs)}
    </nav>
    <a href="contact.html" class="header-cta">{esc(c['cta_book'])}</a>
  </div>
</header>"""


def render_footer(lang, c):
    f = c["footer"]
    nav = c["nav"]
    phone_links = "".join(f'<li><a href="tel:{p}">{p}</a></li>' for p in CONTACT_PHONES)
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
        <a href="index.html" class="brand" style="color:#f8f4ea"><span class="brand-mark">ZH</span><span>BIO Resort<br><small style="color:#c8a24a">ZLATÝ HÝĽ</small></span></a>
        <p>{esc(f['tagline'])}</p>
        {social_html}
      </div>
      <div>
        <h4>{esc(f['nav_heading'])}</h4>
        <ul>
          <li><a href="index.html">{esc(nav['home'])}</a></li>
          <li><a href="about.html">{esc(nav['about'])}</a></li>
          <li><a href="gastronomy.html">{esc(nav['gastro'])}</a></li>
          <li><a href="contact.html">{esc(nav['contact'])}</a></li>
        </ul>
      </div>
      <div>
        <h4>{esc(f['stay_heading'])}</h4>
        <ul>
          <li><a href="farm.html">{esc(nav['farm'])}</a></li>
          <li><a href="hotel.html">{esc(nav['hotel'])}</a></li>
          <li><a href="contact.html">{esc(f['reservation'])}</a></li>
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
      <span><a href="privacy.html">{esc(f['privacy'])}</a> · {esc(f['official_label'])} <a href="https://www.zlatyhyl.sk" target="_blank" rel="noopener">zlatyhyl.sk</a></span>
    </div>
  </div>
</footer>"""


def wrap_page(lang, page, c, langs_order, langs, body, jsonld=""):
    head = render_head(lang, page, c, langs_order, langs)
    header = render_header(lang, page, c, langs_order, langs)
    footer = render_footer(lang, c)
    notice = esc(c["notice_banner"])
    return f"""<!DOCTYPE html>
<html lang="{c['html_lang']}">
<head>
{head}
{jsonld}</head>
<body>

<div class="notice-banner">{notice} <a href="https://www.zlatyhyl.sk" target="_blank" rel="noopener">zlatyhyl.sk</a></div>

{header}

{body}

{footer}

<script src="../assets/js/main.js"></script>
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


def render_home(lang, c):
    p = c["pages"]["home"]
    stats = "".join(
        f'<div class="stat"><div class="num">{esc(s["num"])}</div><div class="label">{esc(s["label"])}</div></div>'
        for s in p["stats"]
    )
    body = f"""<section class="hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="farm.html" class="btn btn-gold">{esc(p['cta_farm'])}</a>
      <a href="hotel.html" class="btn btn-outline">{esc(p['cta_hotel'])}</a>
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
        <div class="property-media media-farm">{esc(p['farm_card_title'])}</div>
        <div class="property-body">
          <h3>{esc(p['farm_card_title'])}</h3>
          <p>{esc(p['farm_card_text'])}</p>
          {tags(p['farm_tags'])}
          <a href="farm.html" class="btn btn-solid">{esc(p['farm_cta'])}</a>
        </div>
      </div>
      <div class="property-card">
        <div class="property-media media-hotel">{esc(p['hotel_card_title'])}</div>
        <div class="property-body">
          <h3>{esc(p['hotel_card_title'])}</h3>
          <p>{esc(p['hotel_card_text'])}</p>
          {tags(p['hotel_tags'])}
          <a href="hotel.html" class="btn btn-solid">{esc(p['hotel_cta'])}</a>
        </div>
      </div>
      <div class="property-card">
        <div class="property-media media-farmpark">{esc(p['farmpark_card_title'])}</div>
        <div class="property-body">
          <h3>{esc(p['farmpark_card_title'])}</h3>
          <p>{esc(p['farmpark_card_text'])}</p>
          {tags(p['farmpark_tags'])}
          <a href="{p['farmpark_url']}" target="_blank" rel="noopener" class="btn btn-solid">{esc(p['farmpark_cta'])}</a>
        </div>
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
        <h3>{esc(p['loc_farm_title'])}</h3>
        <p class="detail">{esc(p['loc_farm_address'])}</p>
        <p>{esc(p['loc_farm_note'])}</p>
        <a href="farm.html">{esc(p['loc_link'])}</a>
      </div>
      <div class="card">
        <h3>{esc(p['loc_hotel_title'])}</h3>
        <p class="detail">{esc(p['loc_hotel_address'])}</p>
        <p>{esc(p['loc_hotel_note'])}</p>
        <a href="hotel.html">{esc(p['loc_link'])}</a>
      </div>
      <div class="card">
        <h3>{esc(p['loc_farmpark_title'])}</h3>
        <p class="detail">{esc(p['loc_farmpark_address'])}</p>
        <p>{esc(p['loc_farmpark_note'])}</p>
        <a href="{p['farmpark_url']}" target="_blank" rel="noopener">{esc(p['loc_link'])}</a>
      </div>
    </div>
  </div>
</section>"""
    return body


def render_about(lang, c):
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
      <a href="farm.html" class="btn btn-solid">{esc(p['cta_farm'])}</a>
      <a href="hotel.html" class="btn btn-solid">{esc(p['cta_hotel'])}</a>
    </div>
  </div>
</section>"""
    return body


def render_farm(lang, c):
    p = c["pages"]["farm"]
    rows = "".join(f'<tr><td>{esc(r["service"])}</td><td>{esc(r["price"])}</td></tr>' for r in p["price_rows"])
    book_href = RESERVATION_FARM_URL or "contact.html"
    book_target = ' target="_blank" rel="noopener"' if RESERVATION_FARM_URL else ""
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="{book_href}" class="btn btn-gold"{book_target}>{esc(p['cta_book'])}</a>
    </div>
  </div>
</section>

<section>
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

<section class="section-alt">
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
      <a href="hotel.html" class="btn btn-solid">{esc(p['cta_hotel'])}</a>
      <a href="contact.html" class="btn btn-outline" style="border-color:var(--green-700);color:var(--green-700) !important;">{esc(p['cta_contact'])}</a>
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
  "url": "{url_for(lang, 'farm')}",
  "priceRange": "€€"
}}
</script>
"""
    return body, jsonld


def render_hotel(lang, c):
    p = c["pages"]["hotel"]
    wellness = "".join(f'<div class="card"><div class="icon">{w["icon"]}</div><h3>{esc(w["title"])}</h3></div>' for w in p["wellness_cards"])
    book_href = RESERVATION_HOTEL_URL or "contact.html"
    book_target = ' target="_blank" rel="noopener"' if RESERVATION_HOTEL_URL else ""
    body = f"""<section class="hero page-hero">
  <div class="hero-inner">
    <span class="eyebrow">{esc(p['hero_eyebrow'])}</span>
    <h1>{esc(p['hero_h1'])}</h1>
    <p class="lead">{esc(p['hero_lead'])}</p>
    <div class="hero-actions">
      <a href="{book_href}" class="btn btn-gold"{book_target}>{esc(p['cta_book'])}</a>
      <a href="contact.html" class="btn btn-outline">{esc(p['cta_wellness'])}</a>
      <a href="contact.html" class="btn btn-outline">{esc(p['cta_gift'])}</a>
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
      <a href="gastronomy.html" class="btn btn-solid">{esc(p['gastro_cta'])}</a>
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
  "url": "{url_for(lang, 'hotel')}",
  "priceRange": "€€€",
  "amenityFeature": [
    {{"@type": "LocationFeatureSpecification", "name": "Wellness & Spa", "value": true}},
    {{"@type": "LocationFeatureSpecification", "name": "Indoor Pool", "value": true}}
  ]
}}
</script>
"""
    return body, jsonld


def render_gastro(lang, c):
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
      <a href="contact.html" class="btn btn-solid">{esc(p['info_cta'])}</a>
    </div>
  </div>
</section>"""
    return body


def render_contact(lang, c):
    p = c["pages"]["contact"]
    options = "".join(f'<option>{esc(o)}</option>' for o in p["form_interest_options"])
    phones_html = "<br>".join(f'<a href="tel:{ph}">{ph}</a>' for ph in CONTACT_PHONES)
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
          <p class="form-note form-success" style="display:none;color:var(--green-700);">{esc(p['form_success'])}</p>
          <p class="form-note">{esc(p['form_note'])}</p>
        </form>
      </div>
    </div>
  </div>
</section>"""
    return body


def render_gdpr(lang, c):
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
    "gastro": render_gastro,
    "contact": render_contact,
    "gdpr": render_gdpr,
}
RENDERERS_WITH_JSONLD = {
    "farm": render_farm,
    "hotel": render_hotel,
}


def build_root_redirect(langs_order, langs):
    default_url = f"{SLUGS['home']}.html"
    picks = "".join(
        f'<li><a href="{l}/index.html">{esc(langs[l]["lang_name"])}</a></li>' for l in langs_order
    )
    lang_list_js = json.dumps(langs_order)
    return f"""<!DOCTYPE html>
<html lang="{DEFAULT_LANG}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta http-equiv="refresh" content="0; url={DEFAULT_LANG}/index.html">
<title>BIO Resort Zlatý Hýľ</title>
<link rel="canonical" href="{url_for(DEFAULT_LANG, 'home')}">
<style>
  body {{ font-family: sans-serif; background:#f8f4ea; color:#26291f; text-align:center; padding:4rem 1rem; }}
  ul {{ list-style:none; padding:0; display:flex; gap:1rem; justify-content:center; flex-wrap:wrap; }}
  a {{ color:#4a6741; text-decoration:none; font-weight:bold; }}
</style>
<script>
  (function () {{
    var available = {lang_list_js};
    var nav = (navigator.language || "sk").slice(0, 2).toLowerCase();
    var target = available.indexOf(nav) !== -1 ? nav : "{DEFAULT_LANG}";
    window.location.replace(target + "/index.html");
  }})();
</script>
</head>
<body>
  <p>BIO Resort Zlatý Hýľ — presmerovávam na <a href="{DEFAULT_LANG}/index.html">{DEFAULT_LANG}/index.html</a>...</p>
  <ul>{picks}</ul>
</body>
</html>
"""


def build_sitemap(langs_order, langs):
    urls = []
    for page in ALL_PAGES:
        for lang in langs_order:
            alt = "\n".join(
                f'      <xhtml:link rel="alternate" hreflang="{langs[l]["html_lang"]}" href="{url_for(l, page)}"/>'
                for l in langs_order
            )
            urls.append(f"""  <url>
    <loc>{url_for(lang, page)}</loc>
{alt}
  </url>""")
    body = "\n".join(urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
{body}
</urlset>
"""


def build_robots():
    return f"""User-agent: *
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""


def main():
    langs_order, langs = load_languages()
    print(f"Jazyky: {', '.join(langs_order)}")
    validate_parity(langs)

    for lang in langs_order:
        c = langs[lang]
        out_dir = os.path.join(ROOT, lang)
        os.makedirs(out_dir, exist_ok=True)

        for page, fn in RENDERERS_SIMPLE.items():
            body = fn(lang, c)
            html = wrap_page(lang, page, c, langs_order, langs, body)
            with open(os.path.join(out_dir, f"{SLUGS[page]}.html"), "w", encoding="utf-8") as f:
                f.write(html)

        for page, fn in RENDERERS_WITH_JSONLD.items():
            body, jsonld = fn(lang, c)
            html = wrap_page(lang, page, c, langs_order, langs, body, jsonld)
            with open(os.path.join(out_dir, f"{SLUGS[page]}.html"), "w", encoding="utf-8") as f:
                f.write(html)

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_root_redirect(langs_order, langs))

    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(build_sitemap(langs_order, langs))

    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(build_robots())

    total_pages = len(langs_order) * len(ALL_PAGES)
    print(f"Hotovo: {total_pages} stránok ({len(langs_order)} jazykov × {len(ALL_PAGES)} stránok) + index.html + sitemap.xml + robots.txt")


if __name__ == "__main__":
    main()
