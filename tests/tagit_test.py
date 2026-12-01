import sqlite3
import tempfile
import unittest
from pathlib import Path

from main import Sovellus
from palvelu import ViitePalvelu
from tietokanta import ViiteVarasto
from tests.stub_io import StubIO


class TestTagit(unittest.TestCase):
    def setUp(self):
        self.yhteys = sqlite3.connect(":memory:")
        self.varasto = ViiteVarasto(self.yhteys)
        self.palvelu = ViitePalvelu(self.varasto)
        for avain in ("eka", "toka"):
            self.palvelu.lisaa_teos({
                "viiteavain": avain, "tekijat": "Testi Tekijä",
                "otsikko": avain, "vuosi": "2022", "kustantaja": ""
            })

    def tearDown(self):
        self.yhteys.close()

    def test_samalla_viitteella_voi_olla_useita_tageja(self):
        self.palvelu.lisaa_tagi("eka", "kandi")
        self.palvelu.lisaa_tagi("eka", "viive")
        for tagi in ("kandi", "viive"):
            self.assertEqual(self.palvelu.hae_tagilla(tagi)[0]["viiteavain"], "eka")

    def test_haku_palauttaa_vain_tagin_viitteet(self):
        self.palvelu.lisaa_tagi("eka", "kandi")
        self.palvelu.lisaa_tagi("toka", "muu")
        self.assertEqual(
            [v["viiteavain"] for v in self.palvelu.hae_tagilla("kandi")], ["eka"]
        )

    def test_sama_tagi_voi_kuulua_useaan_viitteeseen(self):
        for avain in ("eka", "toka"):
            self.palvelu.lisaa_tagi(avain, "kandi")
        self.assertEqual(len(self.palvelu.hae_tagilla("kandi")), 2)

    def test_kirjainkoko_ja_valilyonnit_sivuutetaan(self):
        self.palvelu.lisaa_tagi(" eka ", " ÄÄNI ")
        self.assertEqual(len(self.palvelu.hae_tagilla(" ääni ")), 1)

    def test_duplikaatti_ei_lisaa_toista_linkkia(self):
        self.assertTrue(self.palvelu.lisaa_tagi("eka", "kandi"))
        self.assertFalse(self.palvelu.lisaa_tagi("eka", "KANDI"))
        self.assertEqual(len(self.palvelu.hae_tagilla("kandi")), 1)

    def test_tuntematon_tagi_palauttaa_tyhjan_listan(self):
        self.assertEqual(self.palvelu.hae_tagilla("puuttuu"), [])

    def test_tyhjat_tiedot_hylataan(self):
        for avain, tagi in (("", "kandi"), ("eka", " ")):
            with self.assertRaises(ValueError):
                self.palvelu.lisaa_tagi(avain, tagi)
        with self.assertRaises(ValueError):
            self.palvelu.hae_tagilla(" ")

    def test_olematonta_viitetta_ei_tagiteta(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_tagi("puuttuu", "kandi")
        self.assertEqual(self.yhteys.execute("SELECT COUNT(*) FROM tagit").fetchone()[0], 0)

    def test_viitteen_poisto_poistaa_vain_sen_linkit(self):
        for avain in ("eka", "toka"):
            self.palvelu.lisaa_tagi(avain, "kandi")
        self.palvelu.poista_viite("eka")
        self.assertEqual(
            [v["viiteavain"] for v in self.palvelu.hae_tagilla("kandi")], ["toka"]
        )

    def test_tagit_toimivat_myos_artikkelilla(self):
        self.palvelu.lisaa_artikkeli({
            "viiteavain": "art", "tekijat": "Tekijä", "otsikko": "Artikkeli",
            "vuosi": "2024", "journal": "Lehti"
        })
        self.palvelu.lisaa_tagi("art", "tutkimus")
        self.assertEqual(self.palvelu.hae_tagilla("tutkimus")[0]["tyyppi"], "article")

    def test_kayttoliittyma_lisaa_ja_hakee_tagin(self):
        io = StubIO(["8", "eka", "kandi", "9", "KANDI", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        self.assertIn("Tagi lisätty.", io.tulosteet)
        self.assertIn("[eka] Testi Tekijä: eka (2022).", io.tulosteet)

    def test_kayttoliittyman_virheet_ja_tyhja_haku(self):
        io = StubIO(["8", "puuttuu", "kandi", "9", " ", "9", "muu", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        self.assertIn("Viiteavainta puuttuu ei löytynyt.", io.tulosteet)
        self.assertIn("Anna tagin nimi.", io.tulosteet)
        self.assertIn("Ei hakutuloksia.", io.tulosteet)

    def test_kayttoliittyma_ilmoittaa_duplikaatista(self):
        self.palvelu.lisaa_tagi("eka", "kandi")
        io = StubIO(["8", "eka", "kandi", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        self.assertIn("Tagi on jo liitetty viitteeseen.", io.tulosteet)

    def test_tagit_sailyvat_uudelleenkaynnistyksessa(self):
        with tempfile.TemporaryDirectory() as kansio:
            polku = Path(kansio) / "testi.db"
            with sqlite3.connect(polku) as yhteys:
                varasto = ViiteVarasto(yhteys)
                varasto.lisaa_teos({
                    "viiteavain": "vanha", "tekijat": "Tekijä", "otsikko": "Teos",
                    "vuosi": 2022, "kustantaja": ""
                })
            yhteys.close()
            with sqlite3.connect(polku) as yhteys:
                ViitePalvelu(ViiteVarasto(yhteys)).lisaa_tagi("vanha", "kandi")
            yhteys.close()
            with sqlite3.connect(polku) as yhteys:
                tulokset = ViitePalvelu(ViiteVarasto(yhteys)).hae_tagilla("kandi")
                self.assertEqual(tulokset[0]["viiteavain"], "vanha")
            yhteys.close()


class TestTagienListaus(unittest.TestCase):
    def setUp(self):
        self.yhteys = sqlite3.connect(":memory:")
        self.palvelu = ViitePalvelu(ViiteVarasto(self.yhteys))
        for avain in ("eka", "toka"):
            self.palvelu.lisaa_teos({
                "viiteavain": avain, "tekijat": "Testi Tekijä",
                "otsikko": avain, "vuosi": "2022", "kustantaja": ""
            })

    def tearDown(self):
        self.yhteys.close()

    def test_ilman_tageja_lista_on_tyhja(self):
        self.assertEqual(self.palvelu.listaa_tagit(), [])

    def test_listaus_kertoo_viitteiden_maaran_aakkosjarjestyksessa(self):
        self.palvelu.lisaa_tagi("eka", "kandi")
        self.palvelu.lisaa_tagi("toka", "kandi")
        self.palvelu.lisaa_tagi("eka", "gradu")
        self.assertEqual(
            self.palvelu.listaa_tagit(),
            [{"nimi": "gradu", "maara": 1}, {"nimi": "kandi", "maara": 2}],
        )

    def test_poistetun_viitteen_tagia_ei_lasketa(self):
        self.palvelu.lisaa_tagi("eka", "kandi")
        self.palvelu.lisaa_tagi("toka", "kandi")
        self.palvelu.poista_viite("toka")
        self.assertEqual(self.palvelu.listaa_tagit(), [{"nimi": "kandi", "maara": 1}])

    def test_kayttoliittyma_tulostaa_tagit_maarineen(self):
        self.palvelu.lisaa_tagi("eka", "kandi")
        self.palvelu.lisaa_tagi("toka", "kandi")
        self.palvelu.lisaa_tagi("eka", "gradu")
        io = StubIO(["10", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        self.assertIn("gradu: 1 viite", io.tulosteet)
        self.assertIn("kandi: 2 viitettä", io.tulosteet)

    def test_kayttoliittyma_ilmoittaa_kun_tageja_ei_ole(self):
        io = StubIO(["10", "0"])
        Sovellus(self.palvelu, io).kaynnista()
        self.assertIn("Ei tageja.", io.tulosteet)
