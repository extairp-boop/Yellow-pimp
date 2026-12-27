# Yellow Pimp: ďáblův advokát, pro Marca a Nicka

Posudek napsal samostatný AI agent v roli zkušeného vývojáře manažerských, závodních a inkrementálních her. Vycházel z větve `claude/project-thread-c5ttlh` (`design/navrhy`) a z dokumentu „Co má hráče chytit“. Co je označené „můj odhad“ nebo „navrhuji“, v návrhu není.

## 1. Verdikt
Máte dobrý začátek a vtipný fyzický háček: nesete zákazníka na zádech, pak ho valíte z kopce v nákupním vozíku. Zbytek je zatím seznam systémů bez čísel a bez definované herní smyčky; není řečeno ani to, co je jedna „noc“, jak dlouho trvá a kdy prohrajete. Tři žánry na devíti stupních jsou pro dva amatéry mnohonásobně víc, než dokončíte (můj odhad: roky). Udělejte z toho hru o ujeté dopravě s lehkým managementem, ne tři hry.

## 2. Silné, nesahat
- Každý stupeň přidá novou dovednost, ne jen rychlost.
- Na zádech a ve vozíku: levné na výrobu, vtipné, hned čitelné.
- Vylepšení s nevýhodou a výměna dílů na stejném modelu.
- Telegrafované útoky.
- Kruh v příběhu: na konci zase nesete zákazníka na zádech.
- „Vyrábějte jen rozdělanou kapitolu“ a prototyp z jednoduchých tvarů.

## 3. Největší problémy

**A. Jádro smyčky není navržené.** „Vyzvedni, dovez, dostaň zaplaceno, kup“ se v jedné ulici okouká po pár jízdách, pokud se jízdy neliší. Chybí rozhodnutí během jízdy.
*Oprava:* jízda 60–90 s, dvě trasy (strmá zkratka a dlouhá bezpečná), 3 typy zákazníků, volba zakázky před jízdou. Noc je 5 jízd a po ní výběr odměny.

**B. Rychlost bude dominantní.** Dává víc jízd i vyšší spropitné, tedy dva násobiče. Příklad s vymyšlenými čísly: 10 jízd po 10 + 5 spropitné je 150; o 20 % rychleji je 12 jízd po 10 + 6, tedy 192 (+28 %). Na stupních 1–3 se neplatí benzín, takže brzdou jsou jen nárazy a vyděšení zákazníci. Kdo se naučí nebourat, maxuje rychlost.
*Oprava:* spropitné podle přání zákazníka (spěchající za čas, klidný jen za hladkou jízdu), počet zakázek za noc pevný.

**C. Pašování se vyplatí zneužít.** „Několikrát vyšší výdělek“ proti riziku, které se smaže klidnou jízdou, starostkou a varováním od zákazníků. Scénář: vezu kontraband, u dvou hvězd jedu chvíli klidně, opakuji. I zabavení je jen na jednu noc. Při 3× výdělku se vyplatí, i kdybyste o celou noc přišli v každém druhém pokusu (0,5 × 3 = 1,5 proti 1).
*Oprava:* pašování jako vzácná volitelná zakázka, pozornost klesá jen mezi nocemi a chycení bere pověst.

**D. Spirála dolů a zaseknutí.** Platy a provoz běží každou noc, k tomu přepadení, zabavené vozidlo, pokuty, odveta a přetahování lidí. Špatná noc znamená neplacený tým, odchody, horší pověst a zavřený další stupeň. Odveta navíc trestá úspěch.
*Oprava:* mzdy jako podíl z tržby, pověst nikdy pod dosaženou úroveň, základní jízda vždy dostupná a zisková.

**E. Management a jízda se perou.** Od stupně 7 buď firma vydělá víc a řízení je zbytečné, nebo vás průšvihy řidičů odtahují od správy a jsou to domácí práce. Nosič už od stupně 2 navíc odměňuje čekání.
*Oprava:* zaměstnanci nevydělávají „vedle“, ale násobí to, co jste sami odjeli. Průšvihy lze vždy zaplatit, osobní řešení je bonus. Správa je jen obrazovka mezi nocemi.

**F. Planety rozbíjejí motivaci i rozpočet.** „Začínáš znovu pěšky“ znamená po devíti stupních opakovat nejpomalejší část. Inkrementální hry to unesou, protože reset je levný a rychlý; vy máte ručně dělaný obsah a každá planeta chce nové prostředí a zákazníky. Chybí i vzorec bonusu, takže inflaci nelze posoudit.
*Oprava:* vyhodit prestiž. Měsíc jako jedna finálová kapitola, nebo vůbec.

**G. Rozsah.** 35 postav, kolem 8 způsobů dopravy s různým ovládáním, policie, honičky, závodní AI, rivalové, zaměstnanci, offline výdělek, pašování, kontakty. Jen 4 vlastnosti × 5 úrovní je 20 kroků na vozidlo, při šesti vozidlech 120 k vyvážení.
*Oprava:* cíl první verze jsou stupně 1–3 nebo 1–4 s koncem. Dvě vlastnosti místo čtyř, 3 úrovně.

**H. Grafické prompty míří na jinou hru.** Chtějí fotorealistické deštivé noční město „na úrovni GTA 6“ pro „existující jízdní hru“ s autem. Návrh začíná pěšky, komicky a z jednoduchých tvarů. Prompty odložte až po prototypu.

## 4. Rozpory

**Uvnitř podkladů**
- Engine: návrh říká, že Nick má Godot 4.7.2, a repozitář počítá s Unrealem. NAVAZANI.md uvádí „Unreal Engine 3“; ověřte, zda to není chyba.
- Pašování je „dobrovolné“, ale majitel kosmodromu chce před raketou převézt podezřelou zásilku. A odmítnutý kontakt přejde k rivalovi: jde se pak k raketě vůbec dostat?
- Na každé planetě se začíná pěšky, ale v příběhu je nošení na poslední planetě překvapení po poruše.
- Čísla „pořád rostou“ a planety pokračují, ale existuje „poslední“ planeta.
- Závodění je „nejsilnější“ na stupních 1–6, závody ale přicházejí až na 5–6.

**S Marcovými pravidly**
- „Nikdy nucené čekání“: trénink hrdiny bere čas, kdy nevyděláváte.
- „Nikdy trest za pauzu“: offline strop sám o sobě vadí málo, ale pokud offline běží platy nebo útoky, je to přímé porušení. Napište, že neběží.
- V návrhu chybí: náhodná odměna, strop smůly, pomalé odhalení vzácné odměny, „skoro jsem to dal“, restart jedním kliknutím, těžší obtížnost po výhře, silné finále.
- „V sázce je všechno“ se tluče s hlavním pravidlem a „jen ještě jednou“. Návrh: v sázce je jen výdělek a bonus této noci, nikdy koupené věci.

## 5. Co do prototypu
**Hned:** jedna ulice s kopcem, nošení s kymácením a únavou, vozík se špatnými brzdami, 3 zákazníci, spropitné, okamžitý restart, „chybělo ti 2 s“, jedna volba vylepšení (kolečka nebo sedačka).

**Druhý krok, až první baví:** výtržník, strážník, výběr odměn po noci, nosič.

**Odložit:** motorku a auta, rivaly a čtvrti, hvězdy, zaměstnance s vlastnostmi, podniky, příběh nad rámec úvodu.

**Vyhodit:** planety s resetem, obchod mezi planetami, spokojenost a přetahování lidí, fotorealismus GTA.

**Měřitelné kritérium:** 5 lidí mimo vás, bez vysvětlování. Prototyp prošel, když aspoň 3 z 5 po koupi vozíku sami odjedou další 3 jízdy, nejlepší čas se mezi 1. a 10. pokusem zlepší aspoň o 20 % a aspoň dva umějí říct, co příště zkusí jinak.

## 6. Rozhodněte
1. Jeden engine a přesná verze.
2. Co je hlavní žánr? Doporučení: doprava, zbytek jako koření.
3. PC, nebo mobil? Mění to ovládání, monetizaci i téma.
4. Placená hra s koncem, nebo nekonečná inkrementální?
5. Kolik hodin týdně máte a kdy chcete mít něco venku?
6. Zůstává „pasák“ a název?
7. Kdo má poslední slovo při neshodě a kdo dělá co?

## 7. Rizika obsahu a vydání
Z obecné znalosti, pravidla obchodů nebyla ověřena.
- **Pasák a podniky s hostitelkami:** i bez explicitních scén hra čte jako prostituce. Na Steamu spíš průchozí s popisem obsahu; u Apple a Google vážné riziko odmítnutí; konzole nejasné.
- **Drogy:** vymyšlené látky pomáhají, pašování za odměnu přesto zvedne věkové hodnocení (odhad PEGI 16 nebo 18).
- **Marketing:** slovo „Pimp“ a sexualizované obrázky mohou omezit reklamy a viditelnost.
- **AI grafika:** Steam chce její přiznání. Ověřte licence modelu a LoRA pro prodávanou hru.

Levná pojistka: nechte téma v datech a textech vyměnitelné (např. „noční taxikář“) a pravidla obchodů zkontrolujte dřív, než vznikne grafika.
