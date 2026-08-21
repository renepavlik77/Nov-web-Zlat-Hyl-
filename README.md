# BIO Resort Zlatý Hýľ — nezávislý web (nová stavba)

Statický, viacjazyčný web (čisté HTML/CSS/JS, generovaný jednoduchým Python skriptom bez externých závislostí) inšpirovaný BIO Resortom Zlatý Hýľ — spája BIO farmu & penzión v Nováčanoch a BIO Hotel & Wellness v Hýľove.

## Poznámka k obsahu

Priamy prístup na `zlatyhyl.sk` je v tomto prostredí sieťovo blokovaný (WebFetch aj priame HTTP požiadavky vracajú `EGRESS_BLOCKED` / 403 na úrovni siete — vyskúšané aj na `www.zlatyhyl.sk`, `farma.zlatyhyl.sk`, `biohotel.zlatyhyl.sk`, dokonca aj `google.com`), takže stránky sa nedali automaticky stiahnuť/scrapnuť. Obsah (fakty o ubytovaní, wellness, gastronómii, cenách, kontaktoch) bol preto zostavený z verejne dostupných výňatkov vo vyhľadávaní a prepísaný vlastnými slovami do novej štruktúry, dizajnu a piatich jazykových mutácií. Fotografie neboli kopírované — layout používa vlastné farebné/ilustračné bloky namiesto originálnych obrázkov.

Pred nasadením do produkcie je potrebné:
- overiť a doplniť presné, aktuálne texty a ceny priamo od prevádzkovateľa (obsah je v `content/*.json`, netreba upravovať HTML),
- doplniť skutočné fotografie (s povolením/licenciou),
- napojiť kontaktný formulár na skutočný backend/emailovú službu namiesto `mailto:`,
- doplniť/potvrdiť presné rezervačné odkazy — pozri `RESERVATION_FARM_URL` a `RESERVATION_HOTEL_URL` v `build.py` (hotel používa rezervačný systém **Ellipse** — napojenie sa doladí až pred spustením naostro),
- nechať preklady DE/HU/PL prejsť rodeným hovorcom (SK a EN sú základ, ostatné sú strojovo/AI preložené s dôrazom na presnosť, ale bez natívnej korektúry),
- pri prechode na skutočnú doménu `zlatyhyl.sk` nastaviť premennú prostredia `SITE_BASE_URL` (pozri nižšie) a znovu spustiť `build.py`, aby sedeli canonical/hreflang odkazy a sitemap.

## Viacjazyčnosť — ako pridať ďalší jazyk

Architektúra je pripravená na **ľubovoľný počet jazykov** (čínština, japončina, čokoľvek):

1. Skopíruj `content/en.json` do `content/<kód>.json` (napr. `content/zh.json` pre čínštinu).
2. V rovnakej štruktúre kľúčov preval hodnoty do nového jazyka (nechaj `html_lang` a `lang_name` správne).
3. Spusti `python3 build.py`.

Skript automaticky:
- overí, že novému jazyku nechýbajú/nepribudli žiadne kľúče oproti `content/sk.json` (vypíše presný zoznam, ak nie),
- vygeneruje všetkých 7 stránok pre nový jazyk do `/<kód>/`,
- pridá jazyk do prepínača v hlavičke na všetkých stránkach,
- pridá jazyk do `sitemap.xml` s hreflang prepojeniami na všetky ostatné jazykové verzie.

## Technické SEO

- Pre každú stránku: unikátny `<title>`, meta description, `canonical`, Open Graph a Twitter meta tagy.
- `hreflang` prepojenia medzi všetkými jazykovými verziami tej istej stránky (aj v `<head>`, aj v `sitemap.xml`).
- Štruktúrované dáta (`schema.org/LodgingBusiness`) na stránkach farmy a hotela — pomáha Google pochopiť, že ide o ubytovacie zariadenia (adresa, telefón, cenová kategória).
- `robots.txt` s odkazom na `sitemap.xml`.
- Koreňový `index.html` automaticky presmeruje návštevníka na jazyk podľa jeho prehliadača (s fallbackom na slovenčinu aj bez JavaScriptu cez `<meta http-equiv="refresh">`).

## Štruktúra

```
content/*.json            Zdroj pravdy pre všetky texty, po jednom súbore na jazyk
build.py                  Generátor — vyrobí z content/*.json statické HTML stránky
sk/ en/ de/ hu/ pl/        Vygenerované stránky (index, about, farm, hotel, gastronomy, contact, privacy)
assets/css/style.css      Spoločné štýly
assets/js/main.js         Mobilné menu, správanie kontaktného formulára
index.html                 Koreňové presmerovanie podľa jazyka prehliadača (generované)
sitemap.xml, robots.txt    Generované
```

Stránky v `sk/`, `en/`, `de/`, `hu/`, `pl/` sú **generovaný výstup** — needituj ich priamo, uprav `content/<jazyk>.json` alebo `build.py` a spusti `python3 build.py` znovu.

## Spustenie lokálne

```
python3 build.py
python3 -m http.server 8080
```

a otvoriť `http://localhost:8080/sk/index.html` (alebo `/en/`, `/de/`, `/hu/`, `/pl/`).

## Nastavenie produkčnej domény

`build.py` používa premennú prostredia `SITE_BASE_URL` pre canonical/hreflang odkazy a sitemap. Kým web beží len ako náhľad (napr. na GitHub Pages), necháva sa na náhľadovej adrese. Pri ostrom nasadení na `zlatyhyl.sk`:

```
SITE_BASE_URL=https://www.zlatyhyl.sk python3 build.py
```
