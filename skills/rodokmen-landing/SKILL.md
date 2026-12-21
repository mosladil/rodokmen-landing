---
name: rodokmen-landing
description: Veřejná úvodní stránka rodu (landing) z dat rodokmenu. Na počítači mapa metra, na mobilu graf větví jako v Gitu. Použij, když chce uživatel stránku vytvořit, obnovit po změnách v rodokmenu nebo upravit její vzhled. Spouštěcí fráze „obnov landing“, „aktualizuj landing“, „úvodní stránka rodu“, „uprav landing“, „/rodokmen-landing“. Není to rodinný web se všemi údaji, ten dělá skill rodokmen.
---

# Veřejná úvodní stránka rodu

Skill čte data z projektu rodokmenu a vytvoří jednu stránku pro veřejnost. Data rodokmenu nikdy nemění.
`LANDING_DIR` = složka tohoto skillu („Base directory“). Komunikuj česky, stručně a pro laika.

## Odkud a kam
Spouští se ve složce projektu rodokmenu, tedy tam, kde uživatel pracuje se skillem `rodokmen`. Všechny cesty jsou v projektu:

| Co | Kde |
|---|---|
| Data | `data/osoby.py` (slovník `P`, opakovaní předci `SAME`). Generátor soubor spouští jako Python, proto jen vlastní projekt, nikdy cizí soubor |
| Nastavení | `landing/nastaveni.json` |
| Výstup | `landing/web/index.html` a `landing/web/nahled.png` (obrázek pro sdílení odkazu); z gitu je vyřazuje `landing/.gitignore`, který nástroj založí |

```json
{"web": "https://www.priklad.cz/"}
```

- **Na rod se neptej.** Nástroj ho odvodí z příjmení výchozí osoby (u ženy z příjmení otce) a nadpis vypíše. Tvar zkontroluj;
  když nesedí (neobvyklé příjmení), zapiš správný 2. pád množného čísla do `rod` a řekni to uživateli.
- `web` je adresa stránky, bez ní se nevloží náhled pro sdílení.
- Volitelně `generaci` (kolik generací nakreslit), `jen_otec` (`true` = jen přímá linie po otci; rody žen se připojují jen názvem, např. „Dvořáků“, bez křestních jmen), `styl` (`mapa` = výchozí; `jmena` = jen křestní jména přímé linie po otci, bez let a bez rodů žen, písmo roste od nejstaršího předka k výchozí osobě) a `vystup` (jiná složka, relativní k projektu).
- **Když nastavení chybí**, zeptej se jen na adresu webu a soubor založ. Když ji uživatel ještě nemá, stránku vytvoř bez ní.
- Jednorázově jde totéž zadat v příkazu: `--rod`, `--web`, `--generaci`, `--jen-otec` (`--no-jen-otec` přebije nastavení), `--styl`, `--vystup`.
- Není-li aktuální složka uvnitř projektu rodokmenu, zadej projekt jako první argument. Když nevíš který, zeptej se.

Skill je obecný: jména, adresy ani cesty konkrétní rodiny do něj nepiš, patří do nastavení v projektu.

## Obnovit stránku
Jen když o to uživatel požádá. Změna v rodokmenu sama o sobě důvodem není.

1. Ve složce projektu spusť:
   ```bash
   python3 -I "$LANDING_DIR/tools/landing.py"
   ```
2. Přečti výpis: počet předků a kdo je na stránce jako žijící. Skončí-li chybou, `index.html` se nezměnil;
   nejasný letopočet vyřeš pravidlem ve funkci `roky()`, ne úpravou dat.
3. Otevři stránku a zkontroluj ji na šířku počítače i mobilu (hranice je 760 px): jména se nepřekrývají a nic není uříznuté.
   Když nástroj hlásí možné překryvy nebo je mapa drobná (hodně větví), navrhni méně `generaci`, třeba 5.
4. Řekni uživateli, kde soubory jsou, co přibylo, a že má nahrát **oba** soubory. Nahrává je sám, nikdy je nezveřejňuj za něj.

Obrázek `nahled.png` kreslí Google Chrome. Když chybí, nástroj to ohlásí a nechá dosavadní.

## Co smí na veřejnost
- Z každé osoby jen **jméno a rok narození**. Žádná celá data, úmrtí, místa, příčiny smrti ani poznámky.
- **Žijící jen jménem, bez roku.** Za žijícího se bere i ten, u koho chybí úmrtí a narodil se před méně než 110 lety.
- Rodné příjmení matky na stránce je (s `jen_otec` jako název rodu, takže se z něj dá odvodit). Před prvním zveřejněním na to uživatele upozorni.
- Nejistí předci na stránce jsou a vypadají stejně jako ostatní. Neznámí se vynechávají, linka se vytratí.
- Text stránky je jen nadpis „N. generace linie <rod>“ a obrázek. Bez skriptů, odkazů a cizích zdrojů.
- `nahled.png` je beze jmen a roků.

Pojistky na konci generátoru (chybějící osoba, rok žijícího) neobcházej ani nevypínej. Změnu těchto pravidel musí schválit uživatel.

## Upravit vzhled
- Vše je v `tools/landing.py`: rozmístění linek (`rozvrh`, `rozmisti`), mapa pro počítač (`METRO`), graf pro mobil (`GIT`), barvy a písmo (`CSS`).
- Styl `jmena` má vlastní HTML a CSS (`if STYL == "jmena"`): zelené pozadí, bez obrázku a bez tmavého režimu; velikosti se počítají z počtu generací a délky jmen. Písmo `pismo/BodoniModa.ttf` (Bodoni Moda zúžená na latinku s češtinou, řez opsz 20 a wght 430, aby tenké tahy nezmizely; licence v `pismo/OFL.txt`) se vkládá do stránky.
- Ve stylu `mapa` je linie po meči červená, silnější a s čísly generací (1 = nejstarší známý předek). Stránka má světlý i tmavý režim a na počítači se vejde do okna.
- Zkoušej s `--vystup` do dočasné složky, do výstupní složky zapiš až hotové.
- Po změně zapiš verzi do `VERZE` a `CHANGELOG.md` i do `.claude-plugin/plugin.json` a spusť `tests/test_landing.py` z repozitáře skillu.
