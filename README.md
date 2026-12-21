# Rodokmen: úvodní stránka rodu

Doplněk ke skillu [rodokmen](https://github.com/sarsonj/rodokmen-skill) pro Claude Code. Z vašeho rodokmenu vytvoří
jednu hezkou stránku, kterou můžete ukázat komukoli: **na počítači mapa metra, na mobilu graf větví**.

![Ukázka na počítači: rod jako mapa metra](docs/pocitac.png)

<img src="docs/mobil.png" alt="Ukázka na mobilu: rod jako graf větví" width="320">

*Rodina Novákových na obrázcích je vymyšlená.*

**Autor:** Miroslav Osladil ([mosladil@gmail.com](mailto:mosladil@gmail.com), [GitHub](https://github.com/mosladil))  
**Verze:** 1.0.0, změny jsou v [CHANGELOG.md](CHANGELOG.md)

Skill rodokmen staví podrobný rodinný web chráněný otázkou. Tahle stránka je naopak veřejná, proto ukazuje jen málo:
**jméno a rok narození, u žijících jen jméno**.

## Co budete potřebovat
- [Claude Code](https://claude.com/claude-code) a projekt rodokmenu založený skillem `rodokmen` (stačí soubor `data/osoby.py`).
- Python 3. Nic dalšího se neinstaluje.
- Google Chrome, jen kvůli obrázku pro sdílení odkazu. Bez něj stránka vznikne také.

## Instalace
V Claude Code napište:
```
/plugin marketplace add mosladil/rodokmen-landing
/plugin install rodokmen-landing@rodokmen-landing
```
Pak Claude Code restartujte.

Ručně: stáhněte repozitář a složku `skills/rodokmen-landing` zkopírujte do `~/.claude/skills/`.

## Použití
1. Otevřete Claude Code **ve složce svého rodokmenu**, stejně jako při práci na něm.
2. Napište:
   > Vytvoř úvodní stránku rodu.
3. Claude se napoprvé zeptá na adresu webu a uloží si ji. Rod do nadpisu pozná z příjmení výchozí osoby.
4. Hotová stránka je v rodokmenu ve složce `landing/web/`. Na web nahrajte oba soubory: `index.html` a `nahled.png`.

Když v rodokmenu přibudou předci, napište **„obnov landing“** a soubory nahrajte znovu. Sám od sebe skill nic nemění
ani nezveřejňuje.

## Kde co je
```
váš-rodokmen/
  data/osoby.py            odsud se čte, nikdy se sem nezapisuje
  landing/
    nastaveni.json         adresa webu a další volby
    web/index.html         hotová stránka
    web/nahled.png         obrázek pro sdílení odkazu, beze jmen
```

`nastaveni.json`:
```json
{"web": "https://www.priklad.cz/"}
```

| Klíč | Význam |
|---|---|
| `rod` | rod do nadpisu ve 2. pádě množného čísla (Nováků); jen když se z příjmení odvodí špatně |
| `web` | adresa stránky; bez ní se při sdílení odkazu neukáže obrázek |
| `generaci` | kolik generací nakreslit; výchozí jsou všechny |
| `jen_otec` | `true` = jen přímá linie po otci (otec, děd, praděd…); rody žen se připojují jen názvem, bez křestních jmen; v příkazu `--jen-otec` |
| `styl` | `mapa` = linky a graf větví (výchozí); `jmena` = jen křestní jména přímé linie po otci, bez let a rodů žen, od drobného nejstaršího předka po velkou výchozí osobu; v příkazu `--styl jmena` |
| `vystup` | jiná složka pro výstup, relativní k rodokmenu; výchozí je `landing/web` |

Když má rodokmen hodně větví, je mapa na počítači drobná. Pak pomůže třeba `"generaci": 5`.

## Vyzkoušet bez Claude
Složka `ukazka/` je malý projekt rodokmenu s vymyšlenou rodinou, zatím jen s daty:
```bash
cd ukazka
python3 -I ../skills/rodokmen-landing/tools/landing.py
```
Složku `landing/` v něm založí až nástroj, stejně jako ve vašem rodokmenu. Stránka bude v `ukazka/landing/web/index.html`. Stejný příkaz funguje i ve vašem rodokmenu, všechny volby vypíše `--help`.

## Soukromí
- Na stránku jde jen jméno a rok narození. Úmrtí, místa, příčiny smrti ani poznámky ne.
- U žijících je jen jméno. Za žijícího se bere i člověk bez známého úmrtí, který se narodil před méně než 110 lety.
- Nástroj před zápisem kontroluje, že na stránce není rok narození žijícího. Když tam je, nic nezapíše.
- Stránka obsahuje **jména žijících a rodné příjmení matky**. Před zveřejněním zvažte, jestli vám to nevadí.
- Stránka nemá skripty, odkazy ani nic z cizích serverů. Nástroj nic neposílá na internet.

## Licence
[MIT](LICENSE). Písmo Bodoni Moda má licenci [SIL OFL 1.1](skills/rodokmen-landing/pismo/OFL.txt). Ukázková rodina je zkrácená z ukázky skillu [rodokmen](https://github.com/sarsonj/rodokmen-skill)
(MIT, © 2026 Jindřich Šaršon).
