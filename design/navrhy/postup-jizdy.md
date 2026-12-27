# Yellow pimp: postup vývoje jízdy

Začněte žlutým autem z krabic na testovací dráze. Až se dobře řídí a brzdí, vzniknou z něj ostatní vozidla.

Rozsah, čísla a pořadí jsou návrh k prvnímu ladění, nic z toho ještě není vyzkoušené ve hře. Stupně dopravy vycházejí z [herního návrhu](https://github.com/extairp-boop/yellow-pimp/blob/claude/project-thread-c5ttlh/design/navrhy/herni-navrh.md). Engine zatím není rozhodnutý. Postup počítá s Godotem 4.7.2 a rozdíly pro Unreal jsou níže.

## Proč začít autem, když hra začíná pěšky

Auto má všechno, co ostatní potřebují: pružení, přilnavost, motor, zatáčení a brzdy. Vozík je pak stejný základ bez motoru, sajdkára má tři kola a náklaďák víc hmotnosti. Kdybyste začali vozíkem, museli byste motor a převody dodělávat později.

Mění to pořadí z herního návrhu, kde byl první prototyp nošení na zádech a vozík. Ten přijde na řadu hned po autě, v kroku 6.

## Jak má jízda působit

Jízda je arkádová, ne simulátor. Auto poslechne hned a smyk jde snadno srovnat. Těžké na ní je **dovézt zákazníka v pohodě**. Kdo jede rychle, vydělá na čase, a kdo jede plynule, vydělá na spokojenosti.

## Vozidla

| Stupeň | Vozidlo | Nejvyšší rychlost | Čím je jiné |
| --- | --- | --- | --- |
| 1 | Na zádech | 12 km/h | Není to vozidlo, ale chůze s únavou a kymácením |
| 2 | Vozík | 30 km/h z kopce | Bez motoru. Tlačíš ho, z kopce naskočíš a zatáčíš náklonem |
| 3 | Kolo s vozíkem | 35 km/h | Šlapání unavuje, vozík v zatáčce táhne ven |
| 4 | Motorka se sajdkárou | 80 km/h | Tři kola. Při zatáčení ke straně sajdkáry se sajdkára zvedá |
| 5 | Ojeté žluté auto | 120 km/h | Výchozí vozidlo, podle něj se ladí ostatní |
| 6 | Sporťák | 220 km/h | Silný motor, snadno jde do smyku |
| 6 | Limuzína | 160 km/h | Dlouhá a pohodlná, potřebuje široký oblouk |
| 8 | Náklaďák | 90 km/h | Těžký, široký, lidé na korbě se kácejí |
| 9 | Raketa | podle planety | Vlastní ovládání letu, brzdí se tahem motoru |

Stupeň 7 nemá nové vozidlo, protože v něm přibudou řidiči.

## Brzdění

| Vozidlo | Čím brzdíš | Zpomalení | Z nejvyšší rychlosti zastaví za |
| --- | --- | --- | --- |
| Na zádech | Zastavením, zákazník se překlopí dopředu | 4 m/s² | 1,4 m |
| Vozík | Botou o zem | 2 m/s² | 17 m, z osmiprocentního kopce asi 29 m |
| Kolo s vozíkem | Přední a zadní brzdou | 3,5 m/s² | 14 m |
| Motorka se sajdkárou | Brzdou, stáčí se do strany | 5,5 m/s² | 45 m |
| Ojeté auto | Brzdou, kola se při silném sešlápnutí zablokují | 6,5 m/s² | 85 m |
| Sporťák | Silnou brzdou | 9,5 m/s² | 197 m |
| Limuzína | Brzdou, měkce | 6,5 m/s² | 152 m |
| Náklaďák | Brzdou a motorem | 4 m/s² | 78 m |

Dráha je spočítaná ze vzorce `rychlost² / (2 × zpomalení)` s rychlostí v m/s a platí pro suchou rovinu.

- **Brzda:** drží se déle, brzdí víc. Po zastavení se stejným tlačítkem couvá.
- **Ruční brzda:** zablokuje zadní kola a spustí smyk. Zákazníka vyděsí.
- **Brzdění motorem:** po puštění plynu vozidlo samo zpomaluje.
- **Zablokovaná kola:** vozidlo klouže a nezatáčí. Vylepšení ABS to vyřeší.
- **Povrch:** přilnavost je na suchu 1,0, na mokru 0,7 a na štěrku 0,6. Slabší povrch prodlouží brzdnou dráhu i oblouk v zatáčce.
- **Náklad:** plné vozidlo brzdí hůř a víc se naklání.
- **Měsíc:** kola tam mají asi šestinu přilnavosti. Auto by z 50 km/h místo 15 metrů brzdilo asi 90.

## Typy jízdy

„Typy jízd“ se dají pochopit dvěma způsoby, takže návrh obsahuje oba.

### Jak hráč jede

| Styl | Co děláš | Co získáš | Co riskuješ |
| --- | --- | --- | --- |
| Klidně | Plynulý plyn, brzdíš včas | Spokojenost a pověst | Méně jízd za noc |
| Rychle | Plný plyn, pozdní brzdění | Spropitné za čas | Nehodu a pozornost policie |
| Smykem | Ruční brzda v zatáčce | Rychlý průjezd ostrou zatáčkou | Vyděšeného zákazníka a pneumatiky |

Styl se nepřepíná v menu. Hra ho pozná z toho, jak jedeš.

### Jakou zakázku veze

| Zakázka | Pravidlo |
| --- | --- |
| Běžný zákazník | Rovnováha času a pohodlí |
| Spěchající | Časový limit, pohodlí ho tolik nezajímá |
| VIP | Nesmí to s ním škubat |
| Skupina | Plné, těžké vozidlo |
| Zásilka | Nikdo si nestěžuje, ale policie si tě víc všímá |
| Honička | Ujet z dohledu |
| Závod s rivalem | Být v cíli první |

Do první verze patří jen běžný a spěchající zákazník.

### Pohodlí zákazníka

Hra měří, jak moc to se zákazníkem škube při brzdění, zrychlení i v zatáčce:

- **Do 3 m/s²:** spokojený.
- **3 až 6 m/s²:** drží se a spokojenost klesá.
- **Nad 6 m/s²:** křičí a spropitné rychle mizí.
- **Náraz:** velká jednorázová ztráta. Z vozíku, kola nebo korby může vypadnout.

Vylepšení pohodlí tyto hranice posune nahoru. Vylepšení rychlosti přidá na nejvyšší rychlosti, ale ne na brzdách, takže se brzdná dráha prodlouží.

## Postup krok za krokem

Každý krok končí tím, že si ho oba zahrajete. Další začněte, až ten předchozí splní podmínku.

| Krok | Co vznikne | Hotovo, když |
| --- | --- | --- |
| 0. Dohoda | Jeden engine a jedna verze pro oba | Prázdný projekt se otevře na obou počítačích |
| 1. Testovací dráha | Rovina 300 m se značkami, kruh, slalom, kopce 8 a 15 %, hrboly, obrubník a mokrý úsek | Jde ji celou projít a tlačítkem se vrátit na start |
| 2. Základ jízdy | Auto z krabice: pružení, přilnavost, plyn, zatáčení, kamera | Projede slalom i hrboly a samo se nepřevrátí |
| 3. Brzdění | Brzda, ruční brzda, brzdění motorem, povrchy | Naměřená dráha se od tabulky liší nejvýš o 10 % |
| 4. Zákazník | Nastoupení, pohodlí, čas, spropitné | Rychlá i klidná jízda dávají smysl a chcete jet znovu |
| 5. Další auta | Sporťák a limuzína jen změnou čísel | Každé se řídí znatelně jinak, i když mají stejný model |
| 6. Začátek hry | Na zádech, vozík, kolo, motorka se sajdkárou | Sjedete kopec vozíkem a je to vtipné |
| 7. Náklaďák | Velká hmotnost a skupina na korbě | Prudká zatáčka lidi skácí, klidná ne |
| 8. Napojení na hru | Peníze, vylepšení, poruchy, benzín, policie | Za výdělek jde koupit další stupeň |
| 9. Raketa | Let, nízká gravitace, přistání | Až bude hotové město |

**Nejdůležitější je krok 4.** Když tam jízda nebaví, laďte dál a nepřidávejte vozidla ani grafiku. Realistické modely a město přijdou až po něm.

Nechte zatím stranou převodovku s ručním řazením, promáčknutou karoserii, hustý provoz a hru po síti. Ani jedno nepotřebujete, abyste poznali, jestli je jízda zábavná.

## Technické řešení v Godotu

- **Základ:** vlastní vozidlo na `RigidBody3D`. Každé kolo je paprsek dolů, který počítá pružení a přilnavost.
- **Proč ne hotové `VehicleBody3D`:** [dokumentace Godotu](https://docs.godotengine.org/en/stable/classes/class_vehiclebody3d.html) uvádí, že má známé problémy a pro pokročilejší jízdu doporučuje vlastní řešení. Rychlou zkoušku s ním udělat můžete.
- **Fyzika:** Jolt, 120 kroků za sekundu a zapnutá interpolace fyziky. Rychlá vozidla pak méně proskakují a obraz se netrhá.
- **Čísla mimo kód:** každé vozidlo má vlastní soubor `.tres` s hmotností, výkonem, brzdami, přilnavostí a pružením. Vylepšení tato čísla jen násobí.
- **Kolo:** rovnováhu nepočítejte skutečnou fyzikou. Hra ho drží vzpřímené a naklání ho podle zatáčky.
- **Na zádech a raketa:** mají vlastní ovládání, ale stejnou kameru a stejné měření pohodlí.
- **Měření na obrazovce:** rychlost, zpomalení, brzdná dráha a spokojenost. Bez něj se brzdy ladí naslepo.
- **Testy:** brzdnou dráhu a výpočet spropitného hlídejte automatickými testy, pocit z jízdy hodnoťte sami.

### Který model auta použít

V repozitáři už auto je, ale na jízdu se nehodí každá verze:

- **`art/model_3d/YellowPimp_auto.fbx`:** má čtyři samostatná kola a jen 0,7 MB. Použijte ho hned po krabici.
- **`art/model_3d/high_poly/YellowPimp_auto_HP.glb`:** vypadá nejlíp, ale kola má srostlá s karoserií, takže se nemůžou točit. Má také asi milion trojúhelníků. Před použitím ve hře je potřeba kola oddělit a model zjednodušit.

## Co by se změnilo v Unrealu

Vozidla, brzdění, typy jízdy, čísla i pořadí kroků zůstávají. Změní se provedení:

| Oblast | Godot 4.7.2 | Unreal 5.9 |
| --- | --- | --- |
| Základ vozidla | Vlastní, na `RigidBody3D` | Hotový plugin [Chaos Vehicles](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-set-up-vehicles-in-unreal-engine) pro auta, motorku a náklaďák |
| Co stejně napíšete sami | Všechno | Vozík, kolo, nošení, pohodlí, raketu |
| Jazyk | GDScript | C++, tenké Blueprinty |
| Čísla vozidel | Soubory `.tres` | Data Assets |
| Práce ve dvou | Většina souborů je textová a jde sloučit | Před úpravou assetu ho musíte zamknout |
| Model auta | Oddělená kola | Model s kostrou a kostí pro každé kolo |

Unreal ušetří práci na základu auta a má silnější grafiku. Godot jde lépe upravovat přes Claude Code a na Nikově počítači má větší rezervu. Pro jízdu samotnou stačí oba.

**Engine vyberte hned, je to krok 0.** Kód jízdy se mezi nimi přenést nedá, musel by se napsat znovu.

## Jak si práci rozdělit

| Kdo | Kroky 1 až 4 |
| --- | --- |
| Jeden | Základ jízdy, brzdy a ladění čísel |
| Druhý | Testovací dráha, zákazník a spropitné, úprava modelu auta |

Fyziku vozidla ať mění vždy jen jeden, jinak si budete navzájem rozhazovat ladění. Ovládání zkoušejte oba, na klávesnici i na gamepadu.

## Zadání pro Claude Code

Tohle vložte do Claude Code v kořeni projektu, až bude engine vybraný. Pokrývá kroky 1 až 3.

```text
Přečti design/navrhy/postup-jizdy.md a udělej kroky 1 až 3, nic dalšího.
Engine je [Godot 4.7.2 / Unreal 5.9].

1. Postav testovací dráhu z jednoduchých tvarů podle kroku 1. Přidej návrat na start.
2. Udělej auto z krabice se čtyřmi koly. Čísla dej do datového souboru, ne do kódu.
   Hodnoty vezmi z řádku Ojeté žluté auto.
3. Přidej brzdu s couváním, ruční brzdu, brzdění motorem a povrchy sucho, mokro, štěrk.
4. Na obrazovce ukazuj rychlost, zpomalení a poslední brzdnou dráhu.
5. Napiš automatický test brzdné dráhy ze 120 km/h na suchu. Cíl je 85 m, odchylka do 10 %.

Po každém bodu hru spusť, ukaž mi snímek a počkej na můj souhlas.
Nepřidávej zákazníky, město ani realistickou grafiku.
```
