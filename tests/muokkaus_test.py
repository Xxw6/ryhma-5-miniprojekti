import unittest
from main import Sovellus

class StubSyoteTulostus:
    def __init__(self, syotteet):
        self.syotteet = syotteet
        self.tulosteet = []

    def lue(self, kysymys):
        return self.syotteet.pop(0)

    def kirjoita(self, teksti):
        self.tulosteet.append(teksti)

class StubPalvelu:
    def __init__(self):
        self.viite = None
        self.tagit = []

        self.paivitetty_viite = None
        self.paivitetty_alkuperainen = None

        self.paivitetty_tagi_viiteavain = None
        self.paivitetyt_tagit = None

        self.olemassa_olevat_viiteavaimet = set()

    def hae_viite(self, viiteavain):
        return self.viite

    def hae_viitteen_tagit(self, viiteavain):
        return self.tagit

    def viiteavain_on_olemassa(self, viiteavain):
        return viiteavain in self.olemassa_olevat_viiteavaimet

    def paivita_viite(
        self,
        viite,
        alkuperainen_viiteavain
    ):
        self.paivitetty_viite = viite
        self.paivitetty_alkuperainen = (
            alkuperainen_viiteavain
        )

    def paivita_viitteen_tagit(
        self,
        viiteavain,
        tagit
    ):
        self.paivitetty_tagi_viiteavain = (
            viiteavain
        )

        self.paivitetyt_tagit = tagit

class TestMainMuokkaus(unittest.TestCase):
    def test_lue_oletuksella_palauttaa_syotteen(self):
        syote_tulostus = StubSyoteTulostus(
            syotteet=["uusi arvo"]
        )

        sovellus = Sovellus(
            None,
            syote_tulostus
        )

        arvo = sovellus.lue_oletuksella(
            "Kysymys",
            "oletus"
        )

        self.assertEqual(
            "uusi arvo",
            arvo
        )

    def test_lue_oletuksella_palauttaa_oletuksen_jos_syote_tyhja(self):
        syote_tulostus = StubSyoteTulostus(
            syotteet=[""]
        )

        sovellus = Sovellus(
            None,
            syote_tulostus
        )

        arvo = sovellus.lue_oletuksella(
            "Kysymys",
            "oletus"
        )

        self.assertEqual(
            "oletus",
            arvo
        )

    def test_muokkaa_viitetta_ilmoittaa_jos_viitetta_ei_loydy(self):
        palvelu = StubPalvelu()

        syote_tulostus = StubSyoteTulostus(
            syotteet=["puuttuva"]
        )

        sovellus = Sovellus(
            palvelu,
            syote_tulostus
        )

        sovellus.muokkaa_viitetta()

        self.assertIn(
            "Viitettä 'puuttuva' ei löytynyt.",
            syote_tulostus.tulosteet
        )

    def test_muokkaa_kirjaviitetta(self):
        palvelu = StubPalvelu()

        palvelu.viite = {
            "entry_type": "book",
            "citekey": "vanha",
            "author": "Tekijä",
            "title": "Otsikko",
            "year": "2020",
            "publisher": "Otava"
        }

        palvelu.tagit = ["python"]

        syote_tulostus = StubSyoteTulostus(
            syotteet=[
                "vanha",
                "uusi",
                "Uusi Tekijä",
                "Uusi Otsikko",
                "2024",
                "WSOY",
                "tekoaly, testaus"
            ]
        )

        sovellus = Sovellus(
            palvelu,
            syote_tulostus
        )

        sovellus.muokkaa_viitetta()

        self.assertEqual(
            "uusi",
            palvelu.paivitetty_viite["citekey"]
        )

        self.assertEqual(
            "Uusi Tekijä",
            palvelu.paivitetty_viite["author"]
        )

        self.assertEqual(
            ["tekoaly", "testaus"],
            palvelu.paivitetyt_tagit
        )  

    def test_muokkaa_viitetta_ei_salli_varattua_viiteavainta(self):
        palvelu = StubPalvelu()

        palvelu.viite = {
            "entry_type": "book",
            "citekey": "vanha",
            "author": "Tekijä",
            "title": "Otsikko",
            "year": "2020",
            "publisher": "Otava"
        }

        palvelu.olemassa_olevat_viiteavaimet.add(
            "olemassa"
        )

        syote_tulostus = StubSyoteTulostus(
            syotteet=[
                "vanha",
                "olemassa",
                "",
                "",
                "",
                "",
                ""
            ]
        )

        sovellus = Sovellus(
            palvelu,
            syote_tulostus
        )

        sovellus.muokkaa_viitetta()

        self.assertIn(
            "Viiteavain on jo käytössä.",
            syote_tulostus.tulosteet
        )

        self.assertIsNone(
            palvelu.paivitetty_viite
        )        
