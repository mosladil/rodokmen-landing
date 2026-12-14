#!/usr/bin/env python3
"""Testy generátoru na ukázkové rodině. Spuštění: python3 tests/test_landing.py"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(KOREN, "skills", "rodokmen-landing")
NASTROJ = os.path.join(SKILL, "tools", "landing.py")


class Landing(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.projekt = os.path.join(self.tmp.name, "rodokmen")
        shutil.copytree(os.path.join(KOREN, "ukazka"), self.projekt, ignore=shutil.ignore_patterns("landing"))
        self.web = os.path.join(self.projekt, "landing", "web", "index.html")

    def spust(self, *arg, cwd=None):
        return subprocess.run([sys.executable, "-I", NASTROJ, *arg], cwd=cwd or self.projekt, capture_output=True, text=True, encoding="utf-8")

    def stranka(self):
        with open(self.web, encoding="utf-8") as fh:
            return fh.read()

    def test_vystup_je_v_projektu_i_z_podslozky(self):
        v = self.spust(cwd=os.path.join(self.projekt, "data"))
        self.assertEqual(v.returncode, 0, v.stderr)
        self.assertIn("generace linie Nováků", self.stranka())
        self.assertTrue(os.path.exists(os.path.join(self.projekt, "landing", ".gitignore")))

    def test_zijici_bez_roku_a_nikdo_s_umrtim(self):
        self.spust()
        text = re.sub(r"<style>.*?</style>|<[^>]+>", " ", self.stranka(), flags=re.S)
        self.assertIn("Petr", text)
        for rok in ("1980", "1952", "1955", "1990", "†"):      # narození žijících a úmrtí děda
            self.assertNotIn(rok, text)

    def test_rod_se_odvodi_z_prijmeni(self):
        data = os.path.join(self.projekt, "data", "osoby.py")
        for jmeno, rod in (("Jan Novák", "Nováků"), ("Jan Hájek", "Hájků"), ("Jan Vaněk", "Vaňků"), ("Jan Němec", "Němců"),
                           ("Jan Svoboda", "Svobodů"), ("Jan Novotný", "Novotných"), ("Jan Krejčí", "Krejčích"), ("Jan Janů", "Janů"),
                           ("Jan Bartoň (Bartoš)", "Bartoňů"), ("Jan Šrek", "Šreků"), ("Jan Purkyně", "Purkyňů")):
            with open(data, "w", encoding="utf-8") as fh:       # výchozí osoba je žena, rod určuje otec
                fh.write(f"P = {{1: {{'n': 'Eva Jiná', 'y': '* 1980'}}, 2: {{'n': {jmeno!r}, 'y': '1900–1970'}}}}\n")
            v = self.spust("--vystup", os.path.join(self.tmp.name, "v"))
            self.assertIn(f"linie {rod}\n", v.stdout, v.stderr)

    def test_rod_jde_prepsat(self):
        self.assertIn("linie Novákovců", self.spust("--rod", "Novákovců").stdout)

    def test_mimo_projekt_skonci_chybou(self):
        self.assertNotEqual(self.spust("--rod", "X", cwd=self.tmp.name).returncode, 0)

    def test_generaci_nemeni_cislo_v_nadpisu(self):
        self.spust()
        cele = self.stranka()
        self.assertEqual(self.spust("--generaci", "3").returncode, 0)
        mene = self.stranka()
        nadpis = lambda s: re.search(r"<title>(.*?)</title>", s)[1]
        self.assertEqual(nadpis(cele), nadpis(mene))
        self.assertLess(len(mene), len(cele))

    def test_mobil_dlouha_jmena_se_vejdou(self):
        """Graf pro mobil se rozšíří, aby se nejdelší jméno vešlo (prohlížeč ho pak zmenší na šířku displeje)."""
        osoby = os.path.join(self.projekt, "data", "osoby.py")
        with open(osoby, encoding="utf-8") as fh:
            text = fh.read()
        dlouhe = "Maxmiliána Bartoloměje Kristiána Dlouhého"
        self.assertIn("'n': 'Josef Novák'", text, "v ukázce chybí osoba 2")
        text = text.replace("'n': 'Josef Novák'", f"'n': '{dlouhe}'", 1)
        with open(osoby, "w", encoding="utf-8") as fh:
            fh.write(text)
        v = self.spust()
        self.assertEqual(v.returncode, 0, v.stderr)
        git = re.search(r'<svg class="git"[^>]*viewBox="0 0 (\d+) \d+"(.*?)</svg>', self.stranka(), re.S)
        sirka, obsah = int(git.group(1)), git.group(2)
        self.assertGreater(sirka, 390)
        for x, pismo, jmeno in re.findall(r'<text class="(?:ja|h|j)" x="([\d.]+)" y="[^"]*" font-size="([\d.]+)">([^<]*)</text>', obsah):
            self.assertLessEqual(float(x) + len(jmeno) * float(pismo) * 0.6, sirka, jmeno)

    def test_verze_souhlasi(self):
        with open(os.path.join(SKILL, "VERZE"), encoding="utf-8") as a, open(os.path.join(KOREN, ".claude-plugin", "plugin.json"), encoding="utf-8") as b:
            self.assertEqual(a.read().strip(), json.load(b)["version"])


if __name__ == "__main__":
    unittest.main()
