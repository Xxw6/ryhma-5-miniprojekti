import sqlite3
import unittest

from main import Sovellus
from palvelu import ViitePalvelu
from tietokanta import ViiteVarasto
from tests.stub_io import StubIO


def kirja(**muutokset):
    tiedot = {
        "tekijat": "Tervo, Jari",
        "otsikko": "Ukko",
        "vuosi": "2022",
        "kustantaja": "Otava",
    }
    tiedot.update(muutokset)
    return tiedot


class TestViiteavaimenVaihto(unittest.TestCase):
    def setUp(self):
        self.yhteys = sqlite3.connect(":memory:")
        self.varasto = ViiteVarasto(self.yhteys)
        self.palvelu = ViitePalvelu(self.varasto)
        self.avain = self.palvelu.lisaa_teos(kirja())

    def tearDown(self):
        self.yhteys.close()

    def avaimet(self):
        return [viite["viiteavain"] for viite in self.palvelu.listaa_teokset()]

    def test_varasto_vaihtaa_avaimen(self):
        self.assertTrue(self.varasto.vaihda_viiteavain(self.avain, "TervoUkko"))
        self.assertEqual(self.avaimet(), ["TervoUkko"])

    def test_varasto_palauttaa_false_olemattomalle_avaimelle(self):
        self.assertFalse(self.varasto.vaihda_viiteavain("EiOle2000", "Uusi2000"))

    def test_varasto_varattu_avain_aiheuttaa_virheen(self):
        toinen = self.palvelu.lisaa_teos(kirja(tekijat="Linna, Väinö", vuosi="1954"))

        with self.assertRaisesRegex(ValueError, "on jo käytössä"):
            self.varasto.vaihda_viiteavain(self.avain, toinen)

    def test_palvelu_vaihtaa_avaimen_ja_palauttaa_uuden(self):
        uusi = self.palvelu.vaihda_viiteavain(self.avain, "  TervoUkko  ")

        self.assertEqual(uusi, "TervoUkko")
        self.assertEqual(self.avaimet(), ["TervoUkko"])

    def test_tagit_sailyvat_avaimen_vaihdossa(self):
        self.palvelu.lisaa_tagi(self.avain, "gradu")

        self.palvelu.vaihda_viiteavain(self.avain, "TervoUkko")

        self.assertEqual(self.palvelu.hae_viitteen_tagit("TervoUkko"), ["gradu"])

    def test_olematon_avain_aiheuttaa_virheen(self):
        with self.assertRaisesRegex(ValueError, "ei löytynyt"):
            self.palvelu.vaihda_viiteavain("EiOle2000", "Uusi2000")

    def test_varattu_uusi_avain_aiheuttaa_virheen(self):
        toinen = self.palvelu.lisaa_teos(kirja(tekijat="Linna, Väinö", vuosi="1954"))

        with self.assertRaisesRegex(ValueError, "on jo käytössä"):
            self.palvelu.vaihda_viiteavain(self.avain, toinen)

        self.assertCountEqual(self.avaimet(), [self.avain, toinen])

    def test_tyhja_uusi_avain_aiheuttaa_virheen(self):
        with self.assertRaisesRegex(ValueError, "tyhjä"):
            self.palvelu.vaihda_viiteavain(self.avain, "   ")

    def test_tyhja_vanha_avain_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.vaihda_viiteavain("   ", "Uusi2000")

    def test_valilyonti_uudessa_avaimessa_aiheuttaa_virheen(self):
        with self.assertRaisesRegex(ValueError, "välilyöntejä"):
            self.palvelu.vaihda_viiteavain(self.avain, "Tervo 2022")

    def test_sama_avain_aiheuttaa_virheen(self):
        with self.assertRaisesRegex(ValueError, "sama"):
            self.palvelu.vaihda_viiteavain(self.avain, self.avain)

    def test_kayttoliittyma_vaihtaa_avaimen(self):
        io = StubIO(["15", self.avain, "TervoUkko", "0"])

        Sovellus(self.palvelu, io).kaynnista()

        self.assertIn(f"Viiteavain vaihdettu: {self.avain} -> TervoUkko.", io.tulosteet)

    def test_kayttoliittyma_kertoo_virheesta(self):
        io = StubIO(["15", "EiOle2000", "Uusi2000", "0"])

        Sovellus(self.palvelu, io).kaynnista()

        self.assertIn("Viiteavainta EiOle2000 ei löytynyt.", io.tulosteet)