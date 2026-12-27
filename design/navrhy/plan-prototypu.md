# Yellow Pimp: plán prvního prototypu

Stav k 27. 12. 2026. Rozdělení práce a čísla jsou **návrh**, upravte je, jak vám vyhovuje.

## Rozhodnuto

- **Engine:** Unreal Engine 5.9 (zatím, ověřit na Nickově počítači).
- **První vozítko:** vozík C, dřevěný vozík sousedky Boženy (bez motoru, brzda s botou).
- **První level:** jedna ulice s kopcem.

## Cíl prototypu

Zjistit, jestli je jízda z kopce zábavná. Hráč odnese zákazníka na zádech, koupí (půjčí si) vozík, sjede s ním stejný kopec, dostane zaplaceno a chce jet znovu.

**Hotovo, když:** 5 lidí mimo vás hraje bez vysvětlování, aspoň 3 z 5 po získání vozíku sami odjedou další 3 jízdy a umí říct, co příště zkusí jinak.

Nepatří sem: auto, motorka, rivalové, zaměstnanci s vlastnostmi, noční město ve fotorealistické kvalitě.

## Kdo co dělá

| | Marco: suroviny (assety) | Nick: hra v Unrealu |
|---|---|---|
| Dělá | postavy, vozík, předměty, domy, textury, zvuky | projekt, level, jízda, ovládání, pravidla hry |
| Složka | `art/` | `Source/`, `Content/`, `Config/` |
| Předává | FBX a textury do `art/` | hratelnou verzi k vyzkoušení |

**Hlavní pravidlo:** do `Content/` importuje jen Nick. Nebudete si tak přepisovat soubory a skoro nebudete muset zamykat.

**Nikdo na nikoho nečeká:** Nick začíná hned s šedými kostkami a zkušební postavou z Unrealu (Mannequin). Hotové modely se do hry jen dosadí.

## Postup krok za krokem

| # | Nick | Marco | Hotovo, když |
|---|---|---|---|
| 0 | Založí C++ projekt podle README, `/setup-engine unreal 5.9` | Nastaví si Git LFS a otevře projekt | Prázdný projekt se otevře oběma |
| 1 | Šedá ulice s kopcem (8 % a 15 %), start a cíl, návrat tlačítkem | Model vozíku C (kola zvlášť) | Kopec jde projít pěšky tam a zpět |
| 2 | Vozík z krabic: jízda z kopce, zatáčení náklonem, brzda botou | Zákazník s nákupem a tašky | Vozík sjede kopec a nepřevrátí se sám |
| 3 | Nastoupení zákazníka, pohodlí, čas, spropitné, restart jedním kliknutím | Sousedka Božena | Jízda jde dohrát od začátku do výplaty |
| 4 | **Zkouška zábavy**, ladění čísel | Zkouší a zapisuje, co vadí | Oba chcete jet znovu |
| 5 | Nošení na zádech (chůze, únava, kymácení) | Kostra a animace hrdiny a zákazníka | Jde zákazníka donést nahoru |
| 6 | Strážník a pokuta za náraz | Strážník, lampy, obchod, Žlutá lucerna | Náraz má následek |
| 7 | Jedna volba vylepšení (kolečka, nebo sedačka), nosič | Nosič, domy, mince, zvuky | Test s 5 lidmi |

Krok 4 je nejdůležitější. Když jízda nebaví, laďte ji a nic nepřidávejte.

## Seznam surovin

| Surovina | Pořadí | Stav |
|---|---|---|
| Hrdina | hotový základ | high poly model, chybí kostra a zjednodušení |
| Vozík C | 1 | hotový model a návod v `art/vozitko/model/`, import do Unrealu se ověřuje |
| Zákazník s nákupem, tašky | 2 | náhledy k výběru v `art/postavy/` |
| Sousedka Božena | 3 | náhledy k výběru |
| Strážník | 6 | náhledy k výběru |
| Nosič | 7 | náhledy k výběru |
| Ulice, domy, lampy, obchod, Žlutá lucerna, mince | 6–7 | zatím nic |
| Zvuky: drnčení koleček, náraz, kroky, funění | 7 | zatím nic |

Později (druhý krok): Róza, výtržník, lehký a těžký zákazník.

## Jak předávat modely

Navržené hodnoty pro hru. Dnešní high poly modely mají přes milion trojúhelníků a před použitím se musí zjednodušit.

- **Formát:** FBX s texturami. Jednotky centimetry, osa Z nahoru.
- **Trojúhelníky:** postava do 80 000, vozík do 30 000, drobný předmět do 5 000.
- **Počátek (pivot):** postava mezi chodidly, vozík na zemi uprostřed.
- **Vozík:** čtyři kola a brzda jako samostatné objekty se středem v ose otáčení.
- **Postavy:** v T-póze nebo A-póze, s kostrou kompatibilní s Unreal Mannequinem.
- **Názvy:** `SM_Vozik`, `SK_Hrdina`, `T_Vozik_BaseColor`.
- **Předání:** commit do `art/` a zpráva druhému, co přibylo.

## Podklady

- [Pravidla pro hráče](../../docs/design/Co%20má%20hráče%20chytit.md)
- [Zpětná vazba k návrhu](zpetna-vazba.md)
- [Herní návrh](https://github.com/extairp-boop/yellow-pimp/blob/claude/project-thread-c5ttlh/design/navrhy/herni-navrh.md) (zatím jen ve větvi)
- [Postup vývoje jízdy](https://github.com/extairp-boop/yellow-pimp/blob/claude/project-thread-5vo17g/design/navrhy/postup-jizdy.md) (zatím jen ve větvi). Doporučuje začít autem; tento plán začíná vozíkem.

## Ještě rozhodnout

1. Utáhne Nickův počítač Unreal 5.9?
2. Zůstane repozitář veřejný, nebo ho přepnete na soukromý?
3. Kolik hodin týdně máte a kdy chcete první test?
