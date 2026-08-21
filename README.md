# BIO Resort Zlatý Hýľ — nezávislý web (nová stavba)

Statický, samostatný web (čisté HTML/CSS/JS, bez build kroku a bez závislostí) inšpirovaný BIO Resortom Zlatý Hýľ — spája BIO farmu & penzión v Nováčanoch a BIO Hotel & Wellness v Hýľove.

## Poznámka k obsahu

Priamy prístup na `zlatyhyl.sk` bol v tomto prostredí sieťovo blokovaný (WebFetch aj priame HTTP požiadavky vracali `EGRESS_BLOCKED` / 403), takže stránky sa nedali automaticky stiahnuť/scrapnuť. Obsah (fakty o ubytovaní, wellness, gastronómii, cenách, kontaktoch) bol preto zostavený z verejne dostupných výňatkov vo vyhľadávaní a prepísaný vlastnými slovami do novej štruktúry a dizajnu. Fotografie neboli kopírované — layout používa vlastné farebné/ilustračné bloky namiesto originálnych obrázkov.

Pred nasadením do produkcie odporúčam:
- overiť a doplniť presné, aktuálne texty a ceny priamo od prevádzkovateľa,
- doplniť skutočné fotografie (s povolením/licenciou),
- napojiť kontaktný formulár na skutočný backend/emailovú službu namiesto `mailto:`.

## Štruktúra

```
index.html               Domov
o-nas.html                O nás
bio-farma-penzion.html    BIO Farma & Penzión (Nováčany)
bio-hotel-wellness.html   BIO Hotel & Wellness (Hýľov)
gastronomia.html          Gastronómia
kontakt.html              Kontakt (formulár + mapa)
gdpr.html                 Ochrana osobných údajov
assets/css/style.css      Spoločné štýly
assets/js/main.js         Mobilné menu, drobné UI správanie
assets/js/footer.js       Spoločná pätička vkladaná na každú stránku
```

## Spustenie lokálne

Web nepotrebuje žiadny build proces. Stačí ho servovať staticky, napr.:

```
python3 -m http.server 8080
```

a otvoriť `http://localhost:8080`.
