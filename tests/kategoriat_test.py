import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from main import Sovellus
from palvelu import ViitePalvelu
from tietokanta import ViiteVarasto
from tests.stub_io import StubIO


class TestKategoriat(unittest.TestCase):
    def setUp(self):
        self.yhteys = sqlite3.connect(":memory:")
        self.palvelu = ViitePalvelu(ViiteVarasto(self.yhteys))
        for avain in ("eka", "toka"):
            self.palvelu.lisaa_teos({
                "viiteavain": avain, "tekijat": "Tekijä", "otsikko": avain,
                "vuosi": "2022", "kustantaja": ""
            })

    def tearDown(self):
        self.yhteys.close()

    def test_viite_saa_olla_ilman_kategoriaa(self):
        self.assertEqual(self.palvelu.listaa_kategoriat(), [])
        self.assertEqual(len(self.palvelu.listaa_teokset()), 2)

    def test_haku_palauttaa_vain_kategorian_viitteet(self):
        self.palvelu.aseta_kategoria("eka", "kandi")
        self.assertEqual(
            [v["viiteavain"] for v in self.palvelu.hae_kategorialla("kandi")], ["eka"]
        )

    def test_kategorian_vaihto_korvaa_vanhan(self):
        self.palvelu.aseta_kategoria("eka", "kandi")
        self.palvelu.aseta_kategoria("eka", "gradu")
        self.assertEqual(self.palvelu.hae_kategorialla("kandi"), [])
        self.assertEqual(len(self.palvelu.hae_kategorialla("gradu")), 1)
        self.assertEqual(
            self.yhteys.execute("SELECT COUNT(*) FROM viite_kategoriat").fetchone()[0], 1
        )

    def test_sama_kategoria_usealle_viitteelle_ja_idempotenssi(self):
        for avain in ("eka", "toka", "eka"):
            self.palvelu.aseta_kategoria(avain, "kandi")
        self.assertEqual(len(self.palvelu.hae_kategorialla("kandi")), 2)

    def test_nimien_normalisointi_ja_aakkosjarjestys(self):
        self.palvelu.aseta_kategoria(" eka ", " ÄÄNI ")
        self.palvelu.aseta_kategoria("toka", "gradu")
        self.assertEqual(len(self.palvelu.hae_kategorialla(" ÄäNi ")), 1)
        self.assertEqual(self.palvelu.listaa_kategoriat(), ["gradu", "ääni"])

    def test_tyhjat_tiedot_hylataan(self):
        for avain, nimi in ((" ", "kandi"), ("eka", " ")):
            with self.assertRaises(ValueError):
                self.palvelu.aseta_kategoria(avain, nimi)
        with self.assertRaises(ValueError):
            self.palvelu.hae_kategorialla(" ")

    def test_puuttuva_viite_ei_luo_kategoriaa(self):
        with self.assertRaisesRegex(ValueError, "ei löytynyt"):
            self.palvelu.aseta_kategoria("puuttuu", "kandi")
        self.assertEqual(self.palvelu.listaa_kategoriat(), [])

    def test_tuntematon_kategoria_palauttaa_tyhjan_listan(self):
        self.assertEqual(self.palvelu.hae_kategorialla("puuttuu"), [])

    def test_viitteen_poisto_poistaa_vain_sen_liitoksen(self):
        for avain in ("eka", "toka"):
            self.palvelu.aseta_kategoria(avain, "kandi")
        self.palvelu.poista_viite("eka")
        self.assertEqual(
            [v["viiteavain"] for v in self.palvelu.hae_kategorialla("kandi")], ["toka"]
        )
        self.assertEqual(self.yhteys.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_tagit_toimivat_kategorian_rinnalla(self):
        self.palvelu.lisaa_tagi("eka", "viive")
        self.palvelu.aseta_kategoria("eka", "kandi")
        self.palvelu.aseta_kategoria("eka", "gradu")
        self.assertEqual(len(self.palvelu.hae_tagilla("viive")), 1)

    def test_kaikki_viitetyypit_voivat_kuulua_kategoriaan(self):
        self.palvelu.lisaa_artikkeli({
            "viiteavain": "art", "tekijat": "Tekijä", "otsikko": "Artikkeli",
            "vuosi": "2024", "journal": "Lehti"
        })
        self.palvelu.lisaa_konferenssiviite({
            "viiteavain": "konf", "tekijat": "Tekijä", "otsikko": "Esitys",
            "vuosi": "2024", "booktitle": "Konferenssi"
        })
        for avain in ("eka", "art", "konf"):
            self.palvelu.aseta_kategoria(avain, "kandi")
        self.assertEqual(
            [v["tyyppi"] for v in self.palvelu.hae_kategorialla("kandi")],
            ["book", "article", "inproceedings"]
        )

    def test_tietokanta_estaa_kaksi_kategoriaa_samalle_viitteelle(self):
        self.palvelu.aseta_kategoria("eka", "kandi")
        with self.assertRaises(sqlite3.IntegrityError):
            self.yhteys.execute(
                "INSERT INTO viite_kategoriat SELECT viite_id, kategoria_id FROM viite_kategoriat"
            )

    def test_kayttoliittyma_asettaa_hakee_ja_listaa(self):
        io = StubIO(["12", "eka", "kandi", "13", "KANDI", "14", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        for teksti in ("Kategoria asetettu.", "[eka] Tekijä: eka (2022).", "kandi"):
            self.assertIn(teksti, io.tulosteet)

    def test_kayttoliittyman_virheet_ja_tyhjat_listat(self):
        io = StubIO(["12", "puuttuu", "kandi", "13", " ", "13", "muu", "14", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        for teksti in (
            "Viiteavainta puuttuu ei löytynyt.", "Anna kategorian nimi.",
            "Ei viitteitä tässä kategoriassa.", "Ei kategorioita."
        ):
            self.assertIn(teksti, io.tulosteet)

    def test_vanha_tietokanta_sailyy_ja_kategoria_sailyy_uudelleenkaynnistyksessa(self):
        with tempfile.TemporaryDirectory() as kansio:
            polku = Path(kansio) / "testi.db"
            with closing(sqlite3.connect(polku)) as yhteys:
                yhteys.execute('''CREATE TABLE "references" (
                    id INTEGER PRIMARY KEY, citekey TEXT UNIQUE, entry_type TEXT,
                    author TEXT, title TEXT, year INTEGER, publisher TEXT,
                    journal TEXT, booktitle TEXT, volume TEXT, pages TEXT)''')
                yhteys.execute('''INSERT INTO "references"
                    (citekey, entry_type, author, title, year)
                    VALUES ('vanha', 'book', 'Tekijä', 'Vanha teos', 2020)''')
                yhteys.commit()
                ennen = yhteys.execute('PRAGMA table_info("references")').fetchall()
                palvelu = ViitePalvelu(ViiteVarasto(yhteys))
                palvelu.aseta_kategoria("vanha", "kandi")
                jalkeen = yhteys.execute('PRAGMA table_info("references")').fetchall()
                self.assertEqual(ennen, [tuple(rivi) for rivi in jalkeen])
            with closing(sqlite3.connect(polku)) as yhteys:
                palvelu = ViitePalvelu(ViiteVarasto(yhteys))
                self.assertEqual(palvelu.hae_kategorialla("kandi")[0]["otsikko"], "Vanha teos")
