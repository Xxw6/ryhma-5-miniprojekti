import unittest
from bibtex import muodosta_bibtex, muodosta_viite, suojaa


def teos(**muutokset):
    tiedot = {
        "viiteavain": "Tervo22",
        "tekijat": "Tervo, Jari",
        "otsikko": "Ukko",
        "vuosi": 2022,
        "kustantaja": "Otava",
    }
    tiedot.update(muutokset)
    return tiedot

def artikkeli(**muutokset):
    tiedot = {
        "viiteavain": "Tervo22",
        "tyyppi": "article",
        "tekijat": "Tervo, Jari",
        "otsikko": "Ukko",
        "vuosi": 2022,
        "journal": "Tieteellinen julkaisu",
        "volume": "10",
        "pages": "15-20",
    }
    tiedot.update(muutokset)
    return tiedot

def konferenssiviite(**muutokset):
    tiedot = {
        "viiteavain": "Tervo22",
        "tyyppi": "inproceedings",
        "tekijat": "Tervo, Jari",
        "otsikko": "Esimerkkiartikkeli",
        "vuosi": 2022,
        "booktitle": "Proceedings of Example Conference",
        "volume": "10",
        "pages": "15-20",
        "kustantaja": "Example Publisher",
    }
    tiedot.update(muutokset)
    return tiedot


class TestBibtex(unittest.TestCase):
    def test_kirjaviite_alkaa_tyypilla_ja_avaimella(self):
        self.assertTrue(muodosta_viite(teos()).startswith("@book{Tervo22,"))

    def test_kaikki_kentat_tulevat_mukaan(self):
        viite = muodosta_viite(teos())

        self.assertIn("author = {Tervo, Jari},", viite)
        self.assertIn("title = {Ukko},", viite)
        self.assertIn("year = {2022},", viite)
        self.assertIn("publisher = {Otava},", viite)

    def test_tyhja_kustantaja_jatetaan_pois(self):
        self.assertNotIn("publisher", muodosta_viite(teos(kustantaja="")))

    def test_jokainen_teos_on_oma_merkintansa(self):
        tulos = muodosta_bibtex([teos(), teos(viiteavain="Linna54")])

        self.assertEqual(tulos.count("@book{"), 2)
        self.assertIn("@book{Linna54,", tulos)

    def test_tyhja_lista_tuottaa_tyhjan_tiedoston(self):
        self.assertEqual(muodosta_bibtex([]), "")

    def test_latexin_erikoismerkit_suojataan(self):
        self.assertEqual(suojaa("R&D 100%"), r"R\&D 100\%")

    def test_artikkeliviite_muodostuu_oikealla_tyypilla(self):
        viite = muodosta_viite(artikkeli())

        self.assertTrue(viite.startswith("@article{Tervo22,"))

    def test_artikkelin_kentat_tulevat_mukaan(self):
        viite = muodosta_viite(artikkeli())

        self.assertIn("author = {Tervo, Jari},", viite)
        self.assertIn("title = {Ukko},", viite)
        self.assertIn("journal = {Tieteellinen julkaisu},", viite)
        self.assertIn("year = {2022},", viite)
        self.assertIn("volume = {10},", viite)
        self.assertIn("pages = {15-20},", viite)

    def test_artikkelin_tyhjia_vapaaehtoisia_kenttia_ei_tulosteta(self):
        viite = muodosta_viite(
            artikkeli(volume="", pages="")
        )

        self.assertNotIn("volume", viite)
        self.assertNotIn("pages", viite)

    def test_konferenssiviite_muodostuu_oikealla_tyypilla(self):
        viite = muodosta_viite(konferenssiviite())

        self.assertTrue(viite.startswith("@inproceedings{Tervo22,"))

    def test_konferenssiviitteen_kentat_tulevat_mukaan(self):
        viite = muodosta_viite(konferenssiviite())

        self.assertIn("author = {Tervo, Jari},", viite)
        self.assertIn("title = {Esimerkkiartikkeli},", viite)
        self.assertIn(
            "booktitle = {Proceedings of Example Conference},",
            viite
        )
        self.assertIn("year = {2022},", viite)
        self.assertIn("volume = {10},", viite)
        self.assertIn("pages = {15-20},", viite)
        self.assertIn("publisher = {Example Publisher},", viite)

    def test_konferenssiviitteen_tyhjia_vapaaehtoisia_kenttia_ei_tulosteta(self):
        viite = muodosta_viite(
            konferenssiviite(volume="", pages="", kustantaja="")
        )

        self.assertNotIn("volume", viite)
        self.assertNotIn("pages", viite)
        self.assertNotIn("publisher", viite)

    def test_konferenssiviite_mukana_bibtex_tiedostossa(self):
        tulos = muodosta_bibtex([konferenssiviite()])

        self.assertIn("@inproceedings{Tervo22,", tulos)
        self.assertIn(
            "booktitle = {Proceedings of Example Conference},",
            tulos
        )