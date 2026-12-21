# Co je nového

## 1.2.0 – 21. 12. 2026
- Nový vzhled `--styl jmena` (v nastavení `styl`): jen křestní jména přímé linie po otci na zeleném pozadí. Písmo roste
  od nejstaršího předka k výchozí osobě, bez letopočtů a bez rodů žen. Výchozí zůstává `mapa`.
- Písmo Bodoni Moda je u tohoto vzhledu vložené ve stránce, takže vypadá na všech zařízeních stejně.

## 1.1.0 – 21. 12. 2026
- Přepínač `--jen-otec` (v nastavení `jen_otec`): stránka ukáže jen přímou linii po otci. Rody žen se k ní připojují
  jen názvem („Dvořáků“), bez křestních jmen; žena bez známého příjmení se vynechá.
- Letopočet s měsícem bez dne („† před 9. 1856“) a neznámé narození s hvězdičkou („* ? – po 1876“) už stránku nezastaví.
  Stejně tak „1754 (?)“, „1814/1817“, „mezi 1743 a 1765“, „nejspíš“ a rozmezí narození „* asi 1652–1657“.

## 1.0.1 – 14. 12. 2026
- Mobil: dlouhá jména už nejsou vpravo uříznutá. Graf větví se rozšíří podle nejdelšího jména a prohlížeč ho zmenší
  na šířku displeje (ověřeno při 320, 360, 390 a 760 px). Test na dlouhé jméno.

## 1.0.0 – 14. 12. 2026
První veřejná verze.
- Spouští se přímo v projektu rodokmenu. Nastavení i výstup jsou v jeho složce `landing/`.
- Rod do nadpisu se odvodí z příjmení výchozí osoby.
- Na počítači mapa linek, na mobilu graf větví, světlý i tmavý režim, obrázek pro sdílení odkazu.
- Velké rodokmeny: omezení počtu generací (`--generaci`) a strop na dobu rozmisťování.
