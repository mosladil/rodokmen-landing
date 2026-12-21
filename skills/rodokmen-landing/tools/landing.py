#!/usr/bin/env python3
"""Veřejná úvodní stránka rodu – na počítači mapa linek (metro), na mobilu graf větví (git): data/osoby.py → index.html a nahled.png.
Použití (ve složce projektu rodokmenu): python3 -I landing.py [--rod Nováků] [--web https://www.priklad.cz/] [--generaci 6] [--jen-otec] [--styl mapa|jmena] [--vystup složka]
         python3 -I landing.py <složka projektu> …     když se spouští odjinud
Projekt je zadaná složka, jinak aktuální složka nebo nejbližší nadřazená, ve které je data/osoby.py.
Co v příkazu chybí, doplní se z <projekt>/landing/nastaveni.json (klíče rod, web, generaci, jen_otec, styl, vystup; cesta je relativní k projektu).
Rod do nadpisu se odvodí z příjmení výchozí osoby (Novák → Nováků); --rod je potřeba, jen když tvar nesedí.
Výstup: <projekt>/landing/web/.
Jeden soubor bez skriptů, odkazů a cizích zdrojů; vedle něj nahled.png pro sdílení odkazu (bez jmen, kreslí ho Chrome). Z osob jde ven jen jméno a rok narození; u žijících jen jméno.
Spouští se jen na požádání. Při nejasném letopočtu skončí chybou a nic nezapíše."""
import argparse, base64, datetime, html, json, math, os, random, re, subprocess, sys, tempfile, urllib.parse
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

_a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_a.add_argument("projekt", nargs="?", help="složka projektu rodokmenu (výchozí: aktuální)")
_a.add_argument("--rod", help="rod do nadpisu ve 2. pádě množného čísla (výchozí: odvodí se z příjmení výchozí osoby)")
_a.add_argument("--web", help="adresa, na které stránka poběží; bez ní nebude náhled při sdílení odkazu")
_a.add_argument("--generaci", type=int, help="kolik generací nakreslit (výchozí: všechny)")
_a.add_argument("--jen-otec", action=argparse.BooleanOptionalAction, help="jen přímá linie po otci: otec, děd, praděd…; rody jejich žen jen příjmením, bez křestních jmen (--no-jen-otec přebije nastavení)")
_a.add_argument("--styl", choices=("mapa", "jmena"), help="mapa = linky a graf větví (výchozí); jmena = jen křestní jména přímé linie po otci, od drobného nejstaršího po velké výchozí")
_a.add_argument("--vystup", help="kam stránku uložit (výchozí: landing/web v projektu)")
_a = _a.parse_args()


def ma_data(c):
    return os.path.isfile(os.path.join(c, "data", "osoby.py"))


ROOT = os.path.realpath(os.path.expanduser(_a.projekt or os.getcwd()))
while not _a.projekt and not ma_data(ROOT) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
if not ma_data(ROOT):
    sys.exit("Nenašel jsem data/osoby.py. Spusťte příkaz ve složce projektu rodokmenu, nebo ji zadejte. Nic se nezměnilo.")
SLOZKA = os.path.join(ROOT, "landing")
try:
    with open(os.path.join(SLOZKA, "nastaveni.json"), encoding="utf-8-sig") as fh:
        _u = json.load(fh)
    if not isinstance(_u, dict):
        raise ValueError
except FileNotFoundError:
    _u = {}
except ValueError:
    sys.exit("Soubor landing/nastaveni.json není platný JSON. Stránka se nezměnila.")
ROD = _a.rod or _u.get("rod")
WEB = _a.web or _u.get("web") or ""
WEB = WEB.rstrip("/") + "/" if WEB else ""      # úplná adresa je nutná pro náhled při sdílení
GENERACI = _a.generaci or _u.get("generaci") or 0
if not isinstance(GENERACI, int) or GENERACI < 0 or GENERACI == 1:
    sys.exit("Počet generací musí být celé číslo od 2. Stránka se nezměnila.")
JEN_OTEC = _a.jen_otec if _a.jen_otec is not None else _u.get("jen_otec", False)
if not isinstance(JEN_OTEC, bool):
    sys.exit("Hodnota jen_otec v nastavení musí být true, nebo false. Stránka se nezměnila.")
STYL = _a.styl or _u.get("styl") or "mapa"
if STYL not in ("mapa", "jmena"):
    sys.exit("Hodnota styl v nastavení musí být mapa, nebo jmena. Stránka se nezměnila.")
JEN_OTEC = JEN_OTEC or STYL == "jmena"
# cesta z příkazu platí od aktuální složky, cesta z nastavení od projektu
VYSTUP = (os.path.abspath(os.path.expanduser(_a.vystup)) if _a.vystup
          else os.path.join(ROOT, os.path.expanduser(_u.get("vystup") or os.path.join("landing", "web"))))
OUT = os.path.join(VYSTUP, "index.html")
ns = {}
exec(open(os.path.join(ROOT, "data", "osoby.py"), encoding="utf-8-sig").read(), ns)
P, SAME = dict(ns["P"]), ns.get("SAME", {})
DNES = datetime.date.today()


def gen(k):
    return k.bit_length() - 1


# předek v rodokmenu vícekrát: na místo aliasu zrcadli hlavní osobu i její předky (jako fan_chart.py)
for a, c in sorted(SAME.items()):
    for k in sorted(P):
        d = gen(k) - gen(c)
        if d >= 0 and k >> d == c:
            t = (a << d) | (k - (c << d))
            if d == 0 or t not in P:
                P[t] = P[k]


def zijici(k):
    """Žijící podle poznámky; z opatrnosti i ten, u koho chybí úmrtí a narodil se před méně než 110 lety
    (nebo rok neznáme a jde o rodiče či prarodiče)."""
    p = P[k]
    y = p.get("y") or ""
    if k == 1 or "žijící" in (p.get("note") or "").lower():
        return True
    if "†" in y or re.search(r"\d{4}\D*–\D*\d{4}", y):
        return False
    r = re.search(r"\d{4}", y)
    return int(r.group()) > DNES.year - 110 if r else gen(k) <= 2


def roky(k):
    """Jen roky, s výslovným * a †: rozmezí odhadu úmrtí nesmí vypadat jako délka života."""
    if zijici(k):
        return ""
    y = re.sub(r"(?:\d{1,2}\.\s*){1,2}(?=\d{4})", "", (P[k].get("y") or "").strip())
    if not y:
        return ""
    for co, cim in ((r"nejspíš ", "asi "),
                    (r"(?:asi )?(\d{4}) ?\(\?\)", r"asi \1"),            # 1754 (?) = nejistý rok
                    (r"† ?mezi (\d{4}) a (\d{4})", r"† \1–\2"),
                    (r"(–\s*)(\d{4})/\d{4}$", r"\1asi \2"),             # úmrtí 1814/1817 = jeden z roků
                    (r"^\* ?((?:asi )?\d{4})–\d{4}$", r"* \1"),        # * 1652–1657 bez mezer = rozmezí narození
                    (r"^\* ?(?=\D*\d{4}\s+–\s+\D*\d{4})", "")):       # * 1770 – 1832 = celý život
        y = re.sub(co, cim, y)
    ca = r"(?:asi |kolem |≈ ?|před |po )?"
    for vzor, tvar in (
            (rf"({ca})(\d{{4}})\s*–\s*({ca})(\d{{4}})", None),
            (r"(asi )?† ?(\d{4}–\d{4}|\d{4})", lambda m: f"† {m[1] or ''}{m[2]}"),
            (rf"† ?({ca}\d{{4}})\??", lambda m: f"† {m[1]}"),
            (rf"\*? ?({ca}\d{{4}})\??(?:\s*–\s*\??)?", lambda m: f"* {m[1]}"),
            (rf"(?:\* ?)?\??\s*–\s*({ca}\d{{4}})", lambda m: f"† {m[1]}")):
        m = re.fullmatch(vzor, y)
        if m:
            if tvar:
                return tvar(m)
            return f"{m[1]}{m[2]}–{m[4]}" if not m[3] else f"{m[1]}{m[2]} – {m[3]}{m[4]}"
    sys.exit(f"Nerozumím letopočtu „{y}“ u osoby {k} ({P[k]['n']}) – doplňte pravidlo do roky(). Stránka se nezměnila.")


def narozeni(k):
    """Na stránku jde jen rok narození; kdo má známé jen úmrtí, je bez roku."""
    r = roky(k)
    return "" if r.startswith("†") or not r else "* " + r.lstrip("* ").split("–")[0].strip()


def znama(k):
    return k in P and P[k].get("st") != "unk"


def nejista(k):
    return P[k].get("st") in ("prob", "mh")


# ---------- společné ----------
LINIE = [1]                      # po meči: výchozí osoba, otec, děd…
while znama(2 * LINIE[-1]):
    LINIE.append(2 * LINIE[-1])


def rod_z_prijmeni(p):
    """Příjmení (mužský tvar) → 2. pád množného čísla: Novák → Nováků, Hájek → Hájků, Svoboda → Svobodů, Novotný → Novotných."""
    if p.endswith(("ů", "ých", "ích")):           # Janů, Petrů, Černých
        return p
    if p.endswith("ý"):
        return p + "ch"
    if p.endswith("í"):
        return p + "ch"
    slabik = len(re.findall(r"[aáeéěiíoóuúůyý]", p.lower()))
    if slabik > 1:                                # pohyblivé e: Hájek, Vaněk, Němec, Pavel
        for konec, tvar in (("něk", "ňků"), ("děk", "ďků"), ("těk", "ťků"), ("ěk", "ků"), ("ek", "ků"), ("ec", "ců"), ("avel", "avlů"), ("Karel", "Karlů")):
            if p.endswith(konec):
                return p[:-len(konec)] + tvar
    for konec, tvar in (("ně", "ňů"), ("dě", "ďů"), ("tě", "ťů")):
        if p.endswith(konec):
            return p[:-len(konec)] + tvar
    return (p[:-1] if p[-1] in "aeěo" else p) + "ů"


def rod_zeny(n):
    """Jméno ženy → její rod ve 2. pádě množného čísla: Eva Dvořáková → Dvořáků, Josefa Pokorná → Pokorných. Bez příjmení None."""
    s = re.sub(r"\s*\(.*?\)", "", n).split()
    if len(s) < 2 or not s[-1].isalpha():
        return None
    p = s[-1]
    return p[:-3] + "ů" if p.endswith("ová") else p[:-1] + "ých" if p.endswith("á") else rod_z_prijmeni(p)


def krestni(n):
    """Jméno bez příjmení (to je v nadpisu): Jan Josef Novák (Nowak) → Jan Josef. Jediné slovo zůstane."""
    s = re.sub(r"\s*\(.*?\)", "", n).split()
    return " ".join(s[:-1] or s)


if not ROD:                       # linie jde po meči: u ženy rozhoduje příjmení otce
    _j = re.sub(r"\s*\(.*?\)", "", P[LINIE[1] if len(LINIE) > 1 else 1]["n"]).split()
    if len(_j) < 2 or not _j[-1].isalpha():
        sys.exit("Z výchozí osoby nejde poznat příjmení. Zadejte rod přes --rod. Stránka se nezměnila.")
    ROD = rod_z_prijmeni(_j[-1])
POCET = len(LINIE)               # i při omezení --generaci se číslují všechny známé
CISLO = {k: POCET - i for i, k in enumerate(LINIE)}   # pořadí generace: 1 = nejstarší známý předek po meči
if GENERACI:
    P = {k: p for k, p in P.items() if gen(k) < GENERACI}
    LINIE = [k for k in LINIE if k in P]
if JEN_OTEC:                     # přepínač: jen otec, děd, praděd…; z matek zbude jen název rodu, který se připojil
    _rody_zen = {2 * k + 1: rod_zeny(P[2 * k + 1]["n"]) for k in LINIE if znama(2 * k + 1)}
    P = {**{k: P[k] for k in LINIE}, **{k: {"n": r} for k, r in _rody_zen.items() if r}}
if STYL == "jmena":              # jen křestní jména mužů, bez let a bez rodů žen
    P = {k: {**P[k], "n": krestni(P[k]["n"])} for k in LINIE}
KDO = [k for k in sorted(P) if znama(k)]
HLAVNI = "#E5383B"
PALETA = ["#3B82F6", "#F59E0B", "#10B981", "#8B5CF6", "#EC4899", "#06B6D4", "#84A31F", "#6366F1", "#F97316", "#14B8A6", "#B07D62"]


def cislo(k, x, y, f):           # číslo generace uprostřed kroužku
    return f'<text class="c{" c1" if k == 1 else ""}" x="{x}" y="{y + f * .355:.1f}" font-size="{f}">{CISLO[k]}</text>' if k in CISLO else ""


def koren(k):                    # barva patří rodu; začíná ženou, která se připojila
    return k if k in LINIE or k % 2 else koren(k // 2)


def osoba(k):                     # třídy pro zvýraznění: x = dá se ztlumit, oN = osoba N a její linka k dítěti
    return f"x o{k}"


def cesta_dolu(k):               # od předka přes děti až k výchozí osobě
    return [k >> i for i in range(gen(k) + 1)]


_rody = [k for k in KDO if k not in LINIE and k % 2]
BARVA = {k: HLAVNI if k in LINIE else PALETA[_rody.index(koren(k)) % len(PALETA)] for k in KDO}
jmeno = {k: html.escape(P[k]["n"]) for k in KDO}
SVISLE = 'x1="0" x2="0" y1="1" y2="0"'
prechody = {}                    # neznámé pokračování linky: vyblednutí do ztracena


def ztraceno(x, y, w, delka, k, svisle):
    barva = BARVA[k]
    i = f'{"s" if svisle else "v"}{barva[1:]}'
    prechody[i] = (f'<linearGradient id="{i}" {SVISLE if svisle else ""}>'
                   + f'<stop stop-color="{barva}" stop-opacity="0"/><stop offset="1" stop-color="{barva}" stop-opacity=".75"/></linearGradient>')
    if svisle:
        return f'<rect class="{osoba(k)}" x="{x - w / 2:.1f}" y="{y:.1f}" width="{w}" height="{delka:.1f}" fill="url(#{i})"/>'
    return f'<rect class="{osoba(k)}" x="{x - delka:.1f}" y="{y - w / 2:.1f}" width="{delka:.1f}" height="{w}" fill="url(#{i})"/>'


def svg(trida, sirka, vyska, popis, obsah):
    d = "".join(prechody.values())
    prechody.clear()
    return (f'<svg class="{trida}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sirka:.0f} {vyska:.0f}" role="img" '
            f'aria-label="{popis}"><defs>{d.replace("id=" + chr(34), "id=" + chr(34) + trida[0])}</defs>'
            f'{obsah.replace("url(#", "url(#" + trida[0])}</svg>')


# ---------- počítač: mapa linek ----------
def linka(z):                    # otcovská linie od osoby z do minulosti: jedna rovná linka v jednom pruhu
    r = [z]
    while znama(2 * r[-1]):
        r.append(2 * r[-1])
    return r


LINKY = sorted((linka(k) for k in KDO if k == 1 or k % 2), key=lambda r: (gen(r[0]), r[0]))
KDE = {k: i for i, r in enumerate(LINKY) for k in r}      # osoba → její linka


MATKA = {(KDE[r[0] // 2], gen(r[0]) - 1): i for i, r in enumerate(LINKY) if i}      # (linka, generace) → linka matky


def rozvrh(strana):
    """strana[i] = 1 / -1: linka i se připojuje zdola / shora. Z pořadí linek v každé generaci (nikdy se nekříží)
    spočítá nejtěsnější pruhy; hlavní linka má pruh 0. Vrací (cena, pruhy, popisky, překryvy popisků)."""
    n, konec = len(LINKY), [gen(r[-1]) for r in LINKY]
    pul, vazby, rada = [0] * n, {}, [0]                   # vazby[(a, b)] = o kolik pruhů musí být b pod a
    popis = lambda a, g: (strana[MATKA[a, g]] if (a, g) in MATKA else 0)
    for i in range(1, n):
        rodic = KDE[LINKY[i][0] // 2]
        pul[i] = pul[rodic] or strana[i]
    for g in range(max(konec) + 1):
        for a, b in zip(rada, rada[1:]):                  # popisek pod a nad sebou proti sobě potřebují pruh navíc
            w = 2 if popis(a, g) == -1 and popis(b, g) == 1 and a and b else 1
            vazby[a, b] = max(vazby.get((a, b), 0), w)
        dalsi = []
        for a in rada:
            m = MATKA.get((a, g))
            if m and strana[m] < 0:
                dalsi.append((m, True))
            dalsi.append((a, konec[a] > g))               # končící linka ještě zabírá místo, odbočky ji musí obejít
            if m and strana[m] > 0:
                dalsi.append((m, True))
        for x, (a, zije) in enumerate(dalsi):
            if not zije:
                for b, z in dalsi[:x]:
                    if z:
                        vazby.setdefault((b, a), 0)
                for b, z in dalsi[x + 1:]:
                    if z:
                        vazby.setdefault((a, b), 0)
        rada = [a for a, zije in dalsi if zije]
    pruhy = [0] + [pul[i] for i in range(1, n)]
    zmena = True
    while zmena:
        zmena = False
        for (a, b), w in vazby.items():
            if pul[a] >= 0 and pul[b] > 0 and pruhy[b] < pruhy[a] + w:
                pruhy[b], zmena = pruhy[a] + w, True
            if pul[b] <= 0 and pul[a] < 0 and pruhy[a] > pruhy[b] - w:
                pruhy[a], zmena = pruhy[b] - w, True
    st = {(gen(k), pruhy[i]): popis(i, gen(k)) for k, i in KDE.items()}
    for (g, v), x in sorted(st.items()):                  # kdo nemá matku, dá popisek, kam se vejde
        if not x:
            st[g, v] = 1 if st.get((g, v + 1)) == 1 and v and v + 1 else -1
    kolize = sum(1 for (g, v), x in st.items() if x == -1 and st.get((g, v + 1)) == 1 and v and v + 1)
    delka = sum(abs(pruhy[i] - pruhy[KDE[LINKY[i][0] // 2]]) for i in range(1, n))
    return 8 * (max(pruhy) - min(pruhy)) + delka + 50 * kolize, pruhy, st, kolize


def rozmisti():
    """Která odbočka povede nahoru a která dolů: opakované zlepšování z různých začátků (pevné semínko = stejný výsledek)."""
    if JEN_OTEC:                 # rody žen střídavě shora a zdola; první shora, pod výchozí osobou je její jméno
        z = rozvrh([0] + [-1 if i % 2 else 1 for i in range(1, len(LINKY))])
        return z[1], z[2]
    nah, n, nej = random.Random(9), len(LINKY), None
    zbyva = int(2.6e8 / n ** 2.25)                        # strop pokusů: i stovky předků trvají nejvýš desítky sekund
    for _ in range(60):
        if nej and zbyva <= 0:
            break
        strana = [0] + [nah.choice((1, -1)) for _ in range(1, n)]
        ted = rozvrh(strana)
        zlepseno = True
        while zlepseno and zbyva > 0:
            zlepseno = False
            for i in nah.sample(range(1, n), n - 1):
                for zm in ((i,), (i, nah.randrange(1, n))):
                    nova = list(strana)
                    for x in zm:
                        nova[x] = -nova[x]
                    zk = rozvrh(nova)
                    zbyva -= 1
                    if zk[0] < ted[0]:
                        strana, ted, zlepseno = nova, zk, True
        if nej is None or ted[0] < nej[0]:
            nej = ted
    if nej[3]:
        print(f"POZOR: {nej[3]}× se na mapě pro počítač mohou překrývat jména. Zkuste méně generací (--generaci).")
    return nej[1], nej[2]


_pruhy, POPISEK = rozmisti()
PRUH = {k: _pruhy[i] for k, i in KDE.items()}

SLOUPEC, ROZTEC, MEZERA = 208, 98, 114
VRCH = 84 if any(v == min(PRUH.values()) and x == 1 for (_, v), x in POPISEK.items()) else 16
G, NAHORE = max(gen(k) for k in PRUH), min(PRUH.values())


def mx(k):
    return 104 + SLOUPEC * (G - gen(k))


def my(k):
    v = PRUH[k]
    return VRCH + ROZTEC * (v - NAHORE) + (MEZERA if v >= 0 and NAHORE < 0 else 0) + (MEZERA if v > 0 else 0)


cary, hlavni, body = [], [], []
for k in sorted(PRUH, reverse=True):
    x, y, H = mx(k), my(k), k in LINIE
    cas = f'style="--t:{G - gen(k)}"'
    if not znama(2 * k) and not znama(2 * k + 1):
        cary.append(ztraceno(x, y, 22 if H else 5, 78, k, False))
    if k == 1:
        continue
    x1, y1 = mx(k // 2), my(k // 2)
    if y == y1:
        cesta = f"M{x},{y}H{x1}"
    else:                        # plynulé napojení: linka přijíždí do stanice dítěte vodorovně
        xs = x1 - 136
        cesta = f"M{x},{y}H{xs}C{xs + 76},{y} {x1 - 84},{y1} {x1},{y1}"
    (hlavni if H else cary).append(f'<path class="{osoba(k)}" pathLength="1" {cas} d="{cesta}" stroke="{BARVA[k]}" stroke-width="{22 if H else 5}"/>')
for k in sorted(PRUH):
    x, y, H = mx(k), my(k), k in LINIE
    t = f'<g class="b {osoba(k)}" style="--t:{G - gen(k)}">'
    if k == 1:
        t += (f'<circle cx="{x}" cy="{y}" r="50" fill="{HLAVNI}" opacity=".13"/><circle cx="{x}" cy="{y}" r="32" fill="{HLAVNI}"/>'
              + cislo(1, x, y, 38))
        t += "".join(f'<text class="ja" x="{x}" y="{y + 92 + i * 41}" font-size="39">{s}</text>' for i, s in enumerate(jmeno[1].split(" ", 1)))
    else:
        t += f'<circle class="n" cx="{x}" cy="{y}" r="{21 if H else 7}" stroke="{BARVA[k]}" stroke-width="{6 if H else 3.5}"/>' + cislo(k, x, y, 23)
        f = 26 if H else 25 if JEN_OTEC else 19
        L = [(s, f, "h" if H else "j") for s in jmeno[k].split(" ", 1)] + ([(narozeni(k), 20 if H else 17, "rh" if H else "r")] if narozeni(k) else [])
        zdola = POPISEK[gen(k), PRUH[k]] == 1
        y0 = y - (38 if H else 19) - (len(L) - 1) * f * 1.2 if zdola else y + (55 if H else 30)
        t += "".join(f'<text class="{c}" x="{x}" y="{y0 + i * f * 1.2:.1f}" font-size="{s_}">{s}</text>' for i, (s, s_, c) in enumerate(L))
    body.append(t + "</g>")
METRO = svg("metro", mx(1) + 128, max(my(k) for k in PRUH) + 88,
            f"Rod jako mapa linek: červená linka {html.escape(ROD)}" + (", ke které se v každé generaci připojuje rod ženy" if JEN_OTEC else ", ke které se v každé generaci připojuje rod matky"),
            "".join(cary) + "".join(hlavni) + "".join(body))

# ---------- mobil: graf větví, nejmladší nahoře ----------
PORADI = []


def projdi(k, v):
    PORADI.append((k, v))
    if znama(2 * k + 1):         # nejdřív celá větev matky, pak ve stejném sloupci pokračuje otec
        projdi(2 * k + 1, v + 1)
    if znama(2 * k):
        projdi(2 * k, v)


projdi(1, 0)
VX = {k: 30 + 24 * v for k, v in PORADI}
VY, y = {}, 40
for i, (k, v) in enumerate(PORADI):
    VY[k] = y
    dalsi = PORADI[i + 1][0] if i + 1 < len(PORADI) else 0
    y += 70 if k == 1 else 60 if dalsi in LINIE else 52 if k in LINIE else 44
TX = max(max(VX.values()) + 26, 70 if JEN_OTEC else 0)   # jméno výchozí osoby se nesmí dotýkat jejího kroužku


def sirka_textu(text, pismo, tucne):
    """Odhad šířky textu v jednotkách SVG (průměrná šířka znaku bezpatkového písma, tučné o něco širší)."""
    return len(html.unescape(text)) * pismo * (0.66 if tucne else 0.6)


MALE = 17.5 if JEN_OTEC else 15.5
PRAVY = 390   # pravý okraj grafu: když se dlouhé jméno nevejde do 390, graf se rozšíří a prohlížeč ho zmenší na šířku displeje
cary, hlavni, body = [], [], []
for i, (k, v) in enumerate(PORADI):
    x, y_, H = VX[k], VY[k], k in LINIE
    cas = f'style="--t:{i / 4:.2f}"'
    if znama(2 * k):
        (hlavni if H else cary).append(f'<path pathLength="1" {cas} d="M{x},{y_}V{VY[2 * k]}" stroke="{BARVA[k]}" stroke-width="{12 if H else 3.5}"/>')
    if znama(2 * k + 1):
        xm, ym = VX[2 * k + 1], VY[2 * k + 1]
        h = ym - y_
        cary.append(f'<path pathLength="1" {cas} d="M{x},{y_}C{x},{y_ + h * .62:.1f} {xm},{ym - h * .62:.1f} {xm},{ym}" stroke="{BARVA[2 * k + 1]}" stroke-width="3.5"/>')
    if not znama(2 * k) and not znama(2 * k + 1):
        cary.append(ztraceno(x, y_, 12 if H else 3.5, 32, k, True))
    t = f'<g class="b" {cas}>'
    PRAVY = max(PRAVY, TX + 12 + (sirka_textu(jmeno[1], 29, True) if k == 1 else sirka_textu(jmeno[k], 22 if H else MALE, H)))
    if k == 1:
        t += (f'<circle cx="{x}" cy="{y_}" r="26" fill="{HLAVNI}" opacity=".13"/><circle cx="{x}" cy="{y_}" r="17" fill="{HLAVNI}"/>'
              f'{cislo(1, x, y_, 20)}<text class="ja" x="{TX}" y="{y_ + 10}" font-size="29">{jmeno[1]}</text>')
    else:
        r = narozeni(k)
        t += (f'<circle class="n" cx="{x}" cy="{y_}" r="{12.5 if H else 5.2}" stroke="{BARVA[k]}" stroke-width="{3.6 if H else 2.8}"/>{cislo(k, x, y_, 14)}'
              f'<text class="{"h" if H else "j"}" x="{TX}" y="{y_ + (-2 if r else 5.5)}" font-size="{22 if H else MALE}">{jmeno[k]}</text>'
              + (f'<text class="{"rh" if H else "r"}" x="{TX}" y="{y_ + (17 if H else 14)}" font-size="{15 if H else 13}">{r}</text>' if r else ""))
    body.append(t + "</g>")
GIT = svg("git", PRAVY, max(VY.values()) + 44, "Linie po otci: nahoře nejmladší, pod ním otec, děd a další předci, z boku se připojují rody jejich žen" if JEN_OTEC else "Rod jako graf větví: nahoře nejmladší, každé dítě spojuje větev otce a větev matky",
          "".join(cary) + "".join(hlavni) + "".join(body))

# ---------- stránka: jen nadpis a obrázek ----------
zbytek = html.escape(f"generace linie {ROD}")
nazev = f"{POCET}. {zbytek}"
CSS = """
:root{color-scheme:light dark;--bg:#FCFCFD;--ink:#12151C;--vedle:#4B5362;--rok:#667085;--rokh:#C1272D;--ja:#E5383B}
@media(prefers-color-scheme:dark){:root{--bg:#0F1218;--ink:#F3F5F8;--vedle:#BCC4D0;--rok:#8D97A8;--rokh:#FF8587;--ja:#FF5C60}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}
h1{display:flex;align-items:center;gap:.42em;margin:0;padding:22px clamp(14px,4.6vw,88px) 0;font-size:23px;font-weight:600;letter-spacing:-.028em;line-height:1.1}
h1 b{flex:none;display:grid;place-items:center;width:1.7em;height:1.7em;border-radius:50%;background:#E5383B;color:#FFF;font-weight:600;letter-spacing:-.02em}
main{flex:1}
svg{display:block;width:100%;font-family:inherit}
path{fill:none}
.n{fill:var(--bg)}
text{fill:var(--ink)}
.metro text{text-anchor:middle;paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}
.ja{fill:var(--ja);font-weight:700;letter-spacing:-.025em}
.h{font-weight:750;letter-spacing:-.022em}
.rh{fill:var(--rokh);font-weight:550;font-variant-numeric:tabular-nums}
.j{fill:var(--vedle);font-weight:450;letter-spacing:-.004em}
.r{fill:var(--rok);font-weight:400;font-variant-numeric:tabular-nums}
svg .c{fill:var(--rokh);font-weight:700;text-anchor:middle;stroke:none;font-variant-numeric:tabular-nums}
svg .c1{fill:#FFF}
@media(max-width:760px){.metro{display:none}main{padding:18px 0 24px}.git{max-width:520px}}
@media(min-width:761px){
.git{display:none}
body{height:100vh;min-height:min(640px,56vw)}
h1{padding-top:clamp(16px,3.2vh,48px);font-size:clamp(23px,min(2.9vw,4.6vh),46px)}
main{min-height:0;padding:clamp(6px,1.6vh,28px) clamp(0px,1.6vw,32px) clamp(8px,2vh,32px)}
.metro{height:100%}}
@media(hover:hover){
.metro .x{transition:opacity .25s}
.metro:has(.x:hover) .x{opacity:.28}
ZVYRAZNENI
}
@media screen and (prefers-reduced-motion:no-preference){
path{stroke-dasharray:1;animation:kresli .5s ease-in-out backwards;animation-delay:calc(var(--t)*.16s)}
.b{animation:ukaz .45s ease-out backwards;animation-delay:calc(var(--t)*.16s)}
rect{animation:ukaz 1s ease-out backwards}
@keyframes kresli{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes ukaz{from{opacity:0}}}
""".replace("ZVYRAZNENI", "\n".join(
    f".metro:has(.o{k}:hover) " + (".x" if k == 1 else ":is(" + ",".join(f".o{c}" for c in cesta_dolu(k)) + ")") + "{opacity:1}" for k in KDO))
TELO, POZADI = f"{METRO}\n{GIT}", ("#FCFCFD", "#0F1218")
NADPIS = f"<h1><b>{POCET}.</b> {zbytek}</h1>"
NAHLED_CSS = ("h1{font-size:66px!important;padding:44px 60px 0!important}.metro{width:1200px;margin-top:14px}")
IKONA_BARVY = (HLAVNI, "#fff")
CSP_PISMO = ""

# ---------- styl jmena: každá generace větším písmem, výchozí osoba největší ----------
if STYL == "jmena":
    _n = len(LINIE)

    def pomer(q):                # u dlouhých linií roste písmo pomaleji, aby nejstarší jméno zůstalo čitelné
        return max(q, .056 ** (1 / max(_n - 1, 1)))

    def nejvetsi(q, vyska):      # největší písmo, při kterém se vejde výška všech řádků i šířka nejdelšího jména
        sirka = max(max(len(P[k]["n"]), 4) * .58 * q ** gen(k) for k in LINIE)
        vw = f"{90 / sirka:.2f}vw"
        return f"min({vw},{vyska / (1.06 * sum(q ** i for i in range(_n))):.2f}vh)" if vyska else vw

    try:                         # písmo je vložené přímo ve stránce, aby vypadala všude stejně
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pismo", "BodoniModa.ttf"), "rb") as fh:
            _pismo = base64.b64encode(fh.read()).decode()
    except OSError:
        sys.exit("Ve skillu chybí písmo pismo/BodoniModa.ttf. Stránka se nezměnila.")
    CSP_PISMO = " font-src data:;"
    qp, qm = pomer(.75), pomer(.86)
    TELO = "<ol>" + "".join(f'<li style="--p:{qp ** gen(k):.4f};--m:{qm ** gen(k):.4f};--t:{_n - 1 - gen(k)}">{jmeno[k]}</li>'
                            for k in reversed(LINIE)) + "</ol>"
    NADPIS, POZADI, IKONA_BARVY = f"<h1>{nazev}</h1>", ("#12312B", "#12312B"), ("#12312B", "#FF6B4A")
    CSS = """
@font-face{font-family:"Bodoni Moda";src:url(data:font/ttf;base64,PISMO) format("truetype")}
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100svh;display:flex;flex-direction:column;justify-content:space-between;overflow-x:hidden;background:#12312B;color:#F2E9D8;padding:clamp(18px,2.4vw,36px) clamp(18px,3vw,44px);font-family:"Bodoni Moda",Didot,"Times New Roman",serif;-webkit-font-smoothing:antialiased}
h1{margin:0 0 28px;font-size:clamp(17px,1.5vw,22px);font-weight:400;line-height:1.2}
ol{margin:0;padding:0;list-style:none;font-size:MOBIL}
li{font-size:max(12px,calc(var(--m)*1em));line-height:1.06;letter-spacing:-.02em;white-space:nowrap}
li:last-child{color:#FF6B4A}
@media(min-width:761px){
body{justify-content:flex-end}
h1{position:absolute;top:clamp(18px,2.4vw,36px);right:clamp(18px,3vw,44px);margin:0}
ol{font-size:POCITAC}
li{font-size:max(12px,calc(var(--p)*1em))}}
@media screen and (prefers-reduced-motion:no-preference){
li{animation:ukaz .6s ease-out backwards;animation-delay:calc(var(--t)*.09s)}
@keyframes ukaz{from{opacity:0}}}
""".replace("MOBIL", nejvetsi(qm, 0)).replace("POCITAC", nejvetsi(qp, 89)).replace("PISMO", _pismo)
    NAHLED_CSS = "body{justify-content:center!important;padding:0 80px!important}h1{position:static!important;font-size:104px!important;line-height:1.08!important}"
IKONA = "data:image/svg+xml," + urllib.parse.quote(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="{IKONA_BARVY[0]}"/>'
    f'<text x="32" y="46.5" text-anchor="middle" font-family="system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif" font-size="{42 if POCET < 10 else 34}" font-weight="700" fill="{IKONA_BARVY[1]}">{POCET}</text></svg>')


def nahled(soubor):
    """Obrázek pro sdílení odkazu 1200×630: nadpis a mapa bez jmen a roků (styl jmena: jen nadpis). Bez Chromu zůstane dosavadní."""
    chrome = next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome",
                               "/usr/bin/chromium", r"C:\Program Files\Google\Chrome\Application\chrome.exe") if os.path.exists(c)), None)
    mapa = re.sub(r'<text class="(?!c[ "])[^>]*>[^<]*</text>', "", METRO) if STYL == "mapa" else ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        zdroj, cil = os.path.join(d, "n.html"), os.path.join(d, "n.png")
        with open(zdroj, "w", encoding="utf-8") as fh:
            fh.write(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS.split("@media(max-width")[0].replace("@media(prefers-color-scheme:dark)", "@media not all")}'
                     'body{width:1200px;height:630px;overflow:hidden}'
                     f'{NAHLED_CSS}</style><body>{NADPIS}{mapa}')
        try:
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={os.path.join(d, 'p')}",
                            "--force-device-scale-factor=1", "--window-size=1200,630", f"--screenshot={cil}", "file://" + zdroj],
                           check=True, timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with open(cil, "rb") as a, open(soubor, "wb") as b:
                b.write(a.read())
        except (OSError, TypeError, subprocess.SubprocessError):
            print("POZOR: obrázek pro sdílení se nepodařilo vytvořit (chybí Chrome?), zůstává dosavadní.")


SDILENI = f"""<meta property="og:url" content="{html.escape(WEB)}">
<meta property="og:image" content="{html.escape(WEB)}nahled.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
""" if WEB else ""
stranka = f"""<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{POZADI[0]}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{POZADI[1]}" media="(prefers-color-scheme: dark)">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline';{CSP_PISMO} img-src data:">
<title>{nazev}</title>
<link rel="icon" href="{IKONA}">
<meta property="og:type" content="website">
<meta property="og:locale" content="cs_CZ">
<meta property="og:title" content="{nazev}">
{SDILENI}<style>{CSS}</style>
</head>
<body>
{NADPIS}
<main>
{TELO}
</main>
</body>
</html>
"""
# pojistky: na stránce jsou všichni známí předci a žádný letopočet žijícího
for k in KDO:
    for obr in (METRO, GIT) if STYL == "mapa" else (TELO,):
        if any(cast not in obr for cast in jmeno[k].split(" ", 1)):
            sys.exit(f"Na stránce chybí {P[k]['n']} – nic jsem nezapsal.")
viditelne = re.sub(r"<style>.*?</style>|<[^>]+>", " ", stranka, flags=re.S)
for k in KDO:
    if zijici(k):
        for r in re.findall(r"\d{4}", P[k].get("y") or ""):
            if re.search(rf"\b{r}\b", viditelne) and not any(r in narozeni(j) for j in KDO if j != k):
                sys.exit(f"Rok {r} žijící osoby {P[k]['n']} by byl na stránce – nic jsem nezapsal.")
os.makedirs(VYSTUP, exist_ok=True)
if os.path.realpath(VYSTUP) == os.path.join(SLOZKA, "web") and not os.path.exists(os.path.join(SLOZKA, ".gitignore")):
    with open(os.path.join(SLOZKA, ".gitignore"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# stránka se dá kdykoli vytvořit znovu\nweb/\n")
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(stranka)
nahled(os.path.join(VYSTUP, "nahled.png"))
print(f"Nadpis: {POCET}. generace linie {ROD}")
print(OUT, f"{len(stranka.encode()) // 1024} kB,", len(LINIE if JEN_OTEC else KDO) - 1, "předků; žijící jen jménem:",
      ", ".join(P[k]["n"] for k in (LINIE if JEN_OTEC else KDO) if zijici(k)))
if JEN_OTEC and STYL == "mapa":
    print("Rody žen (jen příjmení):", ", ".join(P[k]["n"] for k in KDO if k not in LINIE) or "žádné")
