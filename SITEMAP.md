# Mapa webu — cieľový stav (podľa reálnych screenshotov)

Tento dokument zachytáva **skutočnú** štruktúru menu jednotlivých sekcií
zlatyhyl.sk, ako ju používateľ postupne poslal cez screenshoty. Slúži ako
zdroj pravdy pre budúce dopĺňanie podstránok — nestavia sa naraz, aby sme
nevytvárali prázdne "pripravujeme" stránky (rovnaký problém, aký audit
vytkol starému webu: duplicitný/chýbajúci obsah).

Stav: ✅ = existuje na novom webe (aj keď zatiaľ ako sekcia inej stránky,
nie samostatná URL) · ⏳ = potvrdené menu, čaká na reálny obsah.

## Domov (/) ✅

## O nás (/o-nas/) ✅ — zatiaľ jedna stránka, reálne menu má 3 podsekcie
- Náš príbeh ⏳
- Naše hodnoty a vízia ⏳
- Certifikáty ekológie ⏳

## BIO Farma & Penzión (/farma/) ✅ — hlavná stránka existuje, submenu nižšie ⏳
- Penzión
  - Ubytujte sa ⏳
  - Online rezervácia ⏳ (pravdepodobne prepojenie na Ellipse)
  - Nezáväzný dopyt ⏳
- Bio produkty ⏳
- Atrakcie farmy
  - Bar & kolky ⏳
  - Prehliadka farmy ⏳
  - Ochutnávka produktov ⏳
  - BioFarm-Park (odkaz na /biofarmpark/) ✅ prepojené
- Podujatia na farme
  - Firemné podujatia ⏳
  - Rodinné oslavy ⏳
  - Exkurzie a prehliadky ⏳
  - Farm Fest ⏳
- Zážitky v okolí ⏳
- Kontakt ✅ (spoločná stránka /kontakt/)

## BIO Hotel & Wellness (/hotel/) ✅ — hlavná stránka existuje, submenu nižšie ⏳
- Ubytovanie ✅ (sekcia na hlavnej stránke)
- Gastronómia ✅ (sekcia na hlavnej stránke)
- Akciové pobyty ⏳
- Wellness ✅ (sekcia na hlavnej stránke)
- Priestory ⏳
- BIO meetings ⏳
- Svadby ⏳
- Galéria ⏳
- Aktivity v okolí ⏳
- Kontakt ✅ (spoločná stránka /kontakt/)

## BIO Farm Park (/biofarmpark/) ⏳ — zatiaľ len "pripravujeme" stub, reálne menu:
- Úvod ✅ (bude obsah domovskej sekcie)
- O farme ⏳
- Zvieratká ⏳
- Atrakcie ⏳
- Galéria ⏳
- Blog ⏳
- Cenník ⏳
- Kontakt (pravdepodobne) ⏳ — posledná položka bola odseknutá na screenshote, over

## Kontakt (/kontakt/) ✅

## Ochrana osobných údajov (/ochrana-osobnych-udajov/) ✅

---

**Poznámka k architektúre:** nová štruktúra má tri rovnocenné sekcie
(Farma / Hotel / Farm Park) na jednej doméne namiesto pôvodných 4
oddelených domén — to je dohodnutá zmena, nie kopírovanie starého menu
1:1. Položky vyššie sú obsahový zoznam toho, čo má web pokrývať, nie
záväzná štruktúra URL (tá sa doladí, keď budeme dopĺňať obsah).
