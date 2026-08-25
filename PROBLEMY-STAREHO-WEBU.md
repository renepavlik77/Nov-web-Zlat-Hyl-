# Zistené problémy na súčasnom webe zlatyhyl.sk

Toto sú konkrétne technické nálezy zo súčasného webu (nie návrh nového —
toto je diagnóza toho, čo je dnes zle a treba to opraviť).

## 1. Fragmentácia na minimálne 4 domény/subdomény pre jeden biznis
`www.zlatyhyl.sk`, `biohotel.zlatyhyl.sk`, `farma.zlatyhyl.sk`, `biofarmpark.sk`
— jeden podnik, štyri oddelené weby. Sťažuje to SEO, tracking aj správu.

## 2. Masívny duplicitný obsah naprieč doménami aj URL štruktúrami
Rovnaký obsah (napr. "Bio produkty", "O nás") existuje súčasne na viacerých
URL, napr. `www.zlatyhyl.sk/penzion-bio-farma/…` AJ
`www.zlatyhyl.sk/bio-farma-penzion/…` (iný prefix, ten istý obsah),
zopakované aj na `biohotel.zlatyhyl.sk`. SEO sila sa delí medzi verzie
namiesto toho, aby sa sústredila na jednu.

## 3. Chyba v taxonómii/štruktúre
Obsah "O nás Bio Farma & Penzión" je servírovaný pod URL
`/bio-hotel-wellness/o-nas/` — obsah farmy je zaradený pod sekciu hotela.

## 4. Nefunkčné/nedokončené odkazy
- Indexovaná URL `biohotel.zlatyhyl.sk/penzion-bio-farma/ubytujte-sa-u-nas/`
  reálne vracia 404.
- Odkaz "Kariéra" v pätičke vedie len späť na homepage (nie na skutočný obsah).

## 5. Tracking nepokrytý všade
- GTM (`GTM-TFXRBG9D`) potvrdený len na `biohotel.zlatyhyl.sk`.
- Na `www.zlatyhyl.sk`, `farma.zlatyhyl.sk` ani duplicitných URL nepotvrdený
  žiadny tracking.
- Nikde nenájdená stopa po Meta (Facebook/Instagram) Pixeli — ak beží
  FB/IG reklama, nedá sa merať jej výkon ani stavať remarketing/lookalike
  publiká.

## 6. Chýbajúci meta description na hlavnej stránke
V zdrojovom kóde `www.zlatyhyl.sk` je meta-description prázdny — Google
si ho preto sám domýšľa vo výsledkoch vyhľadávania.

## 7. Nekonzistentný cookie/consent systém
`www.zlatyhyl.sk` používa `javascript:cookiesSetModal()`,
`biohotel.zlatyhyl.sk` používa `javascript:void(0)` — dva neprepojené
systémy. Treba overiť súlad s Google Consent Mode v2 (od roku 2024 Google
čoraz viac obmedzuje dáta z Ads aj Analytics pri chýbajúcom/nesprávnom
súhlase).

## 8. Booking systém závislý od tretej strany (Ellipse/HORECA GROUP)
Obmedzuje kontrolu nad trackingom aj rýchlosťou webu — konverzie z
rezervácie sa dajú merať len obmedzene.

## 9. Zaujímavosť (nie chyba)
`biohotel.zlatyhyl.sk` obsahuje technické značky pre AI asistentov
(ChatGPT, Gemini) na priame rezervácie cez systém Ellipse.

---

## Odporúčania (zhrnutie)
- Jedna doména, jedna čistá URL štruktúra (bez duplicitných ciest)
- 301 presmerovania zo všetkých starých/duplicitných URL na nové
  (zachovanie pozícií v Google)
- Tracking (GTM, GA4, Meta Pixel) zabudovaný jednotne od prvého dňa
- Vyplnený meta description na každej stránke
- Jednotný, funkčný cookie consent s Google Consent Mode v2
- Ellipse booking engine ostáva len ako "motor v pozadí", nie súčasť
  štruktúry webu

Konkrétny technický postup, ako to celé riešime, je v
[`TECHNICKY-CHECKLIST.md`](./TECHNICKY-CHECKLIST.md).
