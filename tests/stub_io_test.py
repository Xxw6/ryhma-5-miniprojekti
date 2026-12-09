import unittest
import sqlite3
from unittest.mock import Mock, patch

from main import Sovellus, SyoteTulostus
from tests.stub_io import StubIO


class TestStubIO(unittest.TestCase):
    def test_syotteet_luetaan_jarjestyksessa_ja_kysymykset_tallentuvat(self):
        io = StubIO(["1", "Martin2008"])

        self.assertEqual(io.lue("Valinta: "), "1")
        self.assertEqual(io.lue("Viiteavain: "), "Martin2008")
        self.assertEqual(io.kysymykset, ["Valinta: ", "Viiteavain: "])

    def test_tulosteet_tallentuvat_jarjestyksessa(self):
        io = StubIO([])

        io.kirjoita("Ensimmäinen")
        io.kirjoita("Toinen")

        self.assertEqual(io.tulosteet, ["Ensimmäinen", "Toinen"])

    def test_syotteiden_loppumisesta_tulee_selkea_virhe(self):
        io = StubIO([])

        with self.assertRaisesRegex(EOFError, "testisyötteet loppuivat"):
            io.lue("Valinta: ")


class TestValikonIO(unittest.TestCase):
    def test_sovellus_kayttaa_annettua_io_oliota_konsolin_sijaan(self):
        io = StubIO(["0"])
        sovellus = Sovellus(None, io)

        with patch("builtins.input", side_effect=AssertionError("Oikea syöte")):
            with patch("builtins.print", side_effect=AssertionError("Oikea tulostus")):
                sovellus.kaynnista()

        self.assertEqual(io.kysymykset, ["Valinta: "])
        self.assertIn("0 Lopeta", io.tulosteet[0])

    def test_virheellisen_valinnan_jalkeen_voi_lopettaa(self):
        io = StubIO(["virhe", "0"])
        sovellus = Sovellus(None, io)

        sovellus.kaynnista()

        self.assertEqual(io.kysymykset, ["Valinta: ", "Valinta: "])
        self.assertIn("Valitse 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15 tai 0.", io.tulosteet)

class TestSyoteTulostus(unittest.TestCase):
    def test_lue_valittaa_kysymyksen_ja_palauttaa_kayttajan_syotteen(self):
        io = SyoteTulostus()

        with patch("builtins.input", return_value="3") as syote:
            vastaus = io.lue("Valinta: ")

        syote.assert_called_once_with("Valinta: ")
        self.assertEqual(vastaus, "3")

    def test_kirjoita_tulostaa_annetun_tekstin(self):
        io = SyoteTulostus()

        with patch("builtins.print") as tulostus:
            io.kirjoita("Teos tallennettu.")

        tulostus.assert_called_once_with("Teos tallennettu.")

class TestHaunKayttoliittyma(unittest.TestCase):
    def test_haku_nayttaa_kirjaviitteen_tuloksen(self):
        io = StubIO(["7", "Tervo", "2022", "Otava", "0"])
        palvelu = Mock()
        palvelu.hae_viitteet.return_value = [{
            "tyyppi": "book",
            "viiteavain": "Tervo2022",
            "tekijat": "Tervo, Jari",
            "otsikko": "Ukko",
            "vuosi": 2022,
            "kustantaja": "Otava",
        }]

        sovellus = Sovellus(palvelu, io)
        sovellus.kaynnista()

        palvelu.hae_viitteet.assert_called_once_with(
            tekija="Tervo",
            vuosi="2022",
            julkaisu="Otava"
        )
        self.assertIn(
            "[Tervo2022] Tervo, Jari: Ukko (2022). Otava",
            io.tulosteet
        )

    def test_haku_nayttaa_artikkeliviitteen_tuloksen(self):
        io = StubIO(["7", "Tervo", "2022", "Otava", "0"])
        palvelu = Mock()
        palvelu.hae_viitteet.return_value = [{
            "tyyppi": "article",
            "viiteavain": "Tervo2022",
            "tekijat": "Tervo, Jari",
            "otsikko": "Testiartikkeli",
            "vuosi": 2022,
            "journal": "Julkaisu X",
        }]

        sovellus = Sovellus(palvelu, io)
        sovellus.kaynnista()

        self.assertIn(
            "[Tervo2022] Tervo, Jari: "
            "Testiartikkeli (2022). Julkaisu X",
            io.tulosteet
        )

    def test_haku_ilmoittaa_tyhjasta_tuloksesta(self):
        io = StubIO(["7", "Tervo", "2022", "Otava", "0"])
        palvelu = Mock()
        palvelu.hae_viitteet.return_value = []

        sovellus = Sovellus(palvelu, io)
        sovellus.kaynnista()

        self.assertIn("Ei hakutuloksia.", io.tulosteet)

    def test_haku_ilmoittaa_virheellisista_hakuehdoista(self):
        io = StubIO(["7", "Tervo", "2022", "Otava", "0"])
        palvelu = Mock()
        palvelu.hae_viitteet.side_effect = ValueError(
            "Anna vähintään yksi hakuehto."
        )

        sovellus = Sovellus(palvelu, io)
        sovellus.kaynnista()

        self.assertIn(
            "Anna vähintään yksi hakuehto.",
            io.tulosteet
        )

class TestViitteidenLisays(unittest.TestCase):
    def test_kirjaviitteen_lisays_onnistuu(self):
        io = StubIO([
            "Martin2008",
            "Martin, Robert",
            "Clean Code",
            "2008",
            "Prentice Hall"
        ])
        palvelu = Mock()
        palvelu.lisaa_teos.return_value = "Martin2008"

        sovellus = Sovellus(palvelu, io)
        sovellus.lisaa_teos()

        palvelu.lisaa_teos.assert_called_once_with({
            "viiteavain": "Martin2008",
            "tekijat": "Martin, Robert",
            "otsikko": "Clean Code",
            "vuosi": "2008",
            "kustantaja": "Prentice Hall"
        })

        self.assertIn(
            "Teos tallennettu viiteavaimella Martin2008.",
            io.tulosteet
        )

    def test_kirjaviitteen_lisays_ilmoittaa_virheesta(self):
        io = StubIO(["", "Martin", "Clean Code", "2008", ""])
        palvelu = Mock()
        palvelu.lisaa_teos.side_effect = ValueError(
            "Virheellinen teos."
        )

        sovellus = Sovellus(palvelu, io)
        sovellus.lisaa_teos()

        self.assertIn("Virheellinen teos.", io.tulosteet)

    def test_artikkeliviitteen_lisays_onnistuu(self):
        io = StubIO([
            "Martin2020",
            "Martin, Robert",
            "Testiartikkeli",
            "Journal of Testing",
            "2020",
            "5",
            "10-20"
        ])
        palvelu = Mock()
        palvelu.lisaa_artikkeli.return_value = "Martin2020"

        sovellus = Sovellus(palvelu, io)
        sovellus.lisaa_artikkeli()

        palvelu.lisaa_artikkeli.assert_called_once_with({
            "viiteavain": "Martin2020",
            "tekijat": "Martin, Robert",
            "otsikko": "Testiartikkeli",
            "journal": "Journal of Testing",
            "vuosi": "2020",
            "volume": "5",
            "pages": "10-20"
        })

        self.assertIn(
            "Artikkeliviite tallennettu viiteavaimella Martin2020.",
            io.tulosteet
        )

    def test_artikkeliviitteen_lisays_ilmoittaa_virheesta(self):
        io = StubIO(["", "Martin", "Testiartikkeli", "Journal", "2020", "", ""])
        palvelu = Mock()
        palvelu.lisaa_artikkeli.side_effect = ValueError(
            "Virheellinen artikkeli."
        )

        sovellus = Sovellus(palvelu, io)
        sovellus.lisaa_artikkeli()

        self.assertIn("Virheellinen artikkeli.", io.tulosteet)

    def test_konferenssiviitteen_lisays_onnistuu(self):
        io = StubIO([
            "Martin2026",
            "Martin, Robert",
            "Testikonferenssiartikkeli",
            "International Conference on Testing",
            "2026",
            "2",
            "15-25",
            "Testikustantaja"
        ])
        palvelu = Mock()
        palvelu.lisaa_konferenssiviite.return_value = "Martin2026"

        sovellus = Sovellus(palvelu, io)
        sovellus.lisaa_konferenssiviite()

        palvelu.lisaa_konferenssiviite.assert_called_once_with({
            "viiteavain": "Martin2026",
            "tekijat": "Martin, Robert",
            "otsikko": "Testikonferenssiartikkeli",
            "booktitle": "International Conference on Testing",
            "vuosi": "2026",
            "volume": "2",
            "pages": "15-25",
            "kustantaja": "Testikustantaja"
        })

        self.assertIn(
            "Konferenssiviite tallennettu viiteavaimella Martin2026.",
            io.tulosteet
        )

    def test_konferenssiviitteen_lisays_ilmoittaa_virheesta(self):
        io = StubIO([
            "", "Martin", "Testiartikkeli", "Testikonferenssi",
            "2026", "", "", ""
        ])
        palvelu = Mock()
        palvelu.lisaa_konferenssiviite.side_effect = ValueError(
            "Virheellinen konferenssiviite."
        )

        sovellus = Sovellus(palvelu, io)
        sovellus.lisaa_konferenssiviite()

        self.assertIn(
            "Virheellinen konferenssiviite.",
            io.tulosteet
        )

class TestTeostenListaus(unittest.TestCase):
    def test_listaus_ilmoittaa_tyhjasta_listasta(self):
        io = StubIO([])
        palvelu = Mock()
        palvelu.listaa_teokset.return_value = []

        sovellus = Sovellus(palvelu, io)
        sovellus.listaa_teokset()

        self.assertIn("Ei tallennettuja teoksia.", io.tulosteet)

    def test_listaus_nayttaa_erityyppiset_viitteet(self):
        io = StubIO([])
        palvelu = Mock()
        palvelu.listaa_teokset.return_value = [
            {
                "tyyppi": "book",
                "viiteavain": "Kirja2020",
                "tekijat": "Matti Meikalainen",
                "otsikko": "Testikirja",
                "vuosi": 2020,
                "kustantaja": "Testikustantaja"
            },
            {
                "tyyppi": "article",
                "viiteavain": "Artikkeli2021",
                "tekijat": "Maija Mallikas",
                "otsikko": "Testiartikkeli",
                "vuosi": 2021,
                "journal": "Testijulkaisu"
            },
            {
                "tyyppi": "inproceedings",
                "viiteavain": "Konferenssi2022",
                "tekijat": "Teppo Testaaja",
                "otsikko": "Testiesitys",
                "vuosi": 2022,
                "booktitle": "Testikonferenssi"
            }
        ]

        sovellus = Sovellus(palvelu, io)
        sovellus.listaa_teokset()

        self.assertIn(
            "[Kirja2020] Matti Meikalainen: Testikirja (2020). Testikustantaja",
            io.tulosteet
        )
        self.assertIn(
            "[Artikkeli2021] Maija Mallikas: Testiartikkeli (2021). Testijulkaisu",
            io.tulosteet
        )
        self.assertIn(
            "[Konferenssi2022] Teppo Testaaja: Testiesitys (2022). Testikonferenssi",
            io.tulosteet
        )

class TestBibtexTallennus(unittest.TestCase):
    def test_tallennus_tyhjalla_viitelistalla(self):
        io = StubIO([])
        palvelu = Mock()
        palvelu.listaa_teokset.return_value = []

        sovellus = Sovellus(palvelu, io)
        sovellus.tallenna_bibtex()

        self.assertIn("Ei tallennettuja teoksia.", io.tulosteet)
        self.assertEqual(io.kysymykset, [])

    def test_tallennus_oletustiedostonimella(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        io = StubIO([""])
        palvelu = Mock()
        palvelu.listaa_teokset.return_value = [{"testi": "arvo"}]

        sovellus = Sovellus(palvelu, io)

        with tempfile.TemporaryDirectory() as hakemisto:
            polku = Path(hakemisto) / "references.bib"

            with patch("main.Path", side_effect=lambda nimi: Path(hakemisto) / nimi):
                with patch("main.muodosta_bibtex", return_value="@book{testi}") as bibtex:
                    sovellus.tallenna_bibtex()

            self.assertTrue(polku.exists())
            self.assertEqual(polku.read_text(encoding="utf-8"), "@book{testi}")
            bibtex.assert_called_once_with([{"testi": "arvo"}])
            self.assertTrue(any("BibTeX tallennettu:" in t for t in io.tulosteet))

    def test_tallennus_omalla_tiedostonimella(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        io = StubIO(["omat_viitteet.bib"])
        palvelu = Mock()
        palvelu.listaa_teokset.return_value = [{"testi": "arvo"}]

        sovellus = Sovellus(palvelu, io)

        with tempfile.TemporaryDirectory() as hakemisto:
            polku = Path(hakemisto) / "omat_viitteet.bib"

            with patch("main.Path", side_effect=lambda nimi: Path(hakemisto) / nimi):
                with patch("main.muodosta_bibtex", return_value="@article{testi}"):
                    sovellus.tallenna_bibtex()

            self.assertTrue(polku.exists())
            self.assertEqual(
                polku.read_text(encoding="utf-8"),
                "@article{testi}"
            )

class TestViitteenPoisto(unittest.TestCase):
    def test_viitteen_poisto_onnistuu(self):
        io = StubIO([" Testi2024 "])
        palvelu = Mock()

        sovellus = Sovellus(palvelu, io)
        sovellus.poista_viite()

        palvelu.poista_viite.assert_called_once_with(" Testi2024 ")
        self.assertIn("Viite Testi2024 poistettu.", io.tulosteet)

    def test_viitteen_poisto_ilmoittaa_virheesta(self):
        io = StubIO(["Tuntematon2024"])
        palvelu = Mock()
        palvelu.poista_viite.side_effect = ValueError(
            "Viitettä ei löydy."
        )

        sovellus = Sovellus(palvelu, io)
        sovellus.poista_viite()

    def test_haku_nayttaa_konferenssiviitteen(self):
        io = StubIO(["7", "Tervo", "2022", "Testikonferenssi", "0"])
        palvelu = Mock()
        palvelu.hae_viitteet.return_value = [
            {
                "tyyppi": "inproceedings",
                "viiteavain": "Tervo2022",
                "tekijat": "Matti Tervo",
                "otsikko": "Testiesitys",
                "vuosi": 2022,
                "booktitle": "Testikonferenssi"
            }
        ]

        sovellus = Sovellus(palvelu, io)
        sovellus.hae_viitteet()

        self.assertTrue(
            any("Testikonferenssi" in tuloste for tuloste in io.tulosteet)
        )

class TestPaaohjelma(unittest.TestCase):
    @patch("main.Sovellus")
    @patch("main.ViitePalvelu")
    @patch("main.ViiteVarasto")
    @patch("main.sqlite3.connect")
    def test_paaohjelma_kaynnistaa_sovelluksen(
        self, mock_connect, mock_varasto, mock_palvelu, mock_sovellus
    ):
        from main import paaohjelma

        mock_yhteys = mock_connect.return_value
        mock_sovellus.return_value.kaynnista.return_value = None

        paaohjelma()

        mock_connect.assert_called_once()
        mock_varasto.assert_called_once_with(mock_yhteys)
        mock_palvelu.assert_called_once_with(mock_varasto.return_value)
        mock_sovellus.return_value.kaynnista.assert_called_once()

    @patch("main.print")
    @patch("main.sqlite3.connect")
    def test_paaohjelma_kasittelee_eoferrorin(self, mock_connect, mock_print):
        from main import paaohjelma

        mock_connect.side_effect = EOFError()

        paaohjelma()

        mock_print.assert_called_once_with("\nLopetetaan.")

    @patch("main.print")
    @patch("main.sqlite3.connect")
    def test_paaohjelma_kasittelee_tietokantavirheen(
        self, mock_connect, mock_print
    ):
        from main import paaohjelma

        mock_connect.side_effect = sqlite3.Error("Tietokanta ei ole käytettävissä")

        paaohjelma()

        mock_print.assert_called_once_with(
            "Tietokantavirhe: Tietokanta ei ole käytettävissä"
        )

    @patch("main.print")
    @patch("main.sqlite3.connect")
    def test_paaohjelma_kasittelee_keyboardinterruptin(
        self, mock_connect, mock_print
    ):
        from main import paaohjelma

        mock_connect.side_effect = KeyboardInterrupt()

        paaohjelma()

        mock_print.assert_called_once_with("\nLopetetaan.")