# Společný projekt (Unreal Engine + Claude Code)

Pracovní název, klidně přejmenujte.

## Co nainstalovat (oba)
1. Git pro Windows (obsahuje Git Bash a Git LFS)
2. Python 3
3. Epic Games Launcher a Unreal Engine 5.9 (oba stejnou verzi)
4. Visual Studio s vývojem her v C++ (verze podle [požadavků Epicu](https://dev.epicgames.com/documentation/unreal-engine/hardware-and-software-specifications-for-unreal-engine))
5. Claude Code, každý se svým účtem

## Založení na GitHubu (udělá jeden z vás)
1. Na github.com vytvoř **soukromý** prázdný repozitář (bez README a .gitignore).
2. V Settings > Collaborators pozvi druhého.
3. V této složce:

```powershell
git remote add origin https://github.com/TVUJ-UCET/NAZEV.git
```
```powershell
git push -u origin main
```

## Připojení druhého
```powershell
git lfs install
```
```powershell
git clone https://github.com/TVUJ-UCET/NAZEV.git
```

## Jednou na každém počítači (ve složce projektu)
Nastav si vlastní jméno a e-mail, ať je vidět, kdo co udělal:

```powershell
git config user.name "Tvoje jmeno"
```
```powershell
git config user.email "tvuj@email"
```

## Založení hry (udělá jeden, po instalaci Unrealu)
1. V Unrealu vytvoř nový **C++** projekt jinde (dočasně), šablonu podle žánru.
2. Zkopíruj sem do kořene `.uproject` a složky `Source`, `Content`, `Config`.
3. Otevři Claude Code v této složce a spusť `/setup-engine unreal 5.9`.
4. Commit a push.

## Každodenní postup
1. `git pull`
2. Nová větev na jeden úkol: `git switch -c boj/uhyb`
3. Před úpravou existujícího assetu nebo mapy ho zamkni:
```powershell
git lfs lock Content/Cesta/K_Souboru.uasset
```
4. Commit, push, pull request, sloučit do `main` (ideálně ten samý nebo další den).
5. Po sloučení do `main` odemkni:
```powershell
git lfs unlock Content/Cesta/K_Souboru.uasset
```

Přehled zámků: `git lfs locks`

## Pravidla pro assety
- `.uasset` a `.umap` nejde sloučit. **Neupravuj, co nemáš zamčené.**
- Soubor jen pro čtení znamená, že ho nemáš zamčený. Neodškrtávej to ručně ve Windows.
- Úplně nový soubor zamykat nemusíš.
- Zamykání funguje až po připojení na GitHub.
- U map zapněte World Partition a One File Per Actor, ať si méně lezete do zelí.

## Claude Code
- Spouštěj ho vždy **v kořeni projektu**, jinak se nenačtou hooky a zákazy.
- Co má vědět i Claude toho druhého, napiš do `docs/` nebo `CLAUDE.md` a commitni.
- Osobní nastavení patří do `project.local.yaml` (necommituje se).
- Unreal MCP (experimentální) si každý zapíná ve svém editoru, viz [dokumentace](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor).

## Kdo co dělá
| Oblast | Kdo |
|---|---|
| Suroviny (postavy, vozítka, textury, zvuky), složka `art/` | Marco |
| Hra v Unrealu (level, jízda, kód), složky `Source/`, `Content/`, `Config/` | Nick |

Postup krok po kroku: [plán prvního prototypu](design/navrhy/plan-prototypu.md).

Herní studio agentů: [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios), licence MIT v `.claude/LICENSE-CCGS`.
