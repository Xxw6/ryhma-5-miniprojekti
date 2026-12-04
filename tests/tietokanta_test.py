import sqlite3
import unittest
from tietokanta import ViiteVarasto


class TestViiteVarasto(unittest.TestCase):

    def setUp(self):
        self.yhteys = sqlite3.connect(":memory:")
        self.yhteys.row_factory = sqlite3.Row
        self.yhteys.execute("""
            CREATE TABLE "references" (
                id INTEGER PRIMARY KEY,
                citekey TEXT NOT NULL UNIQUE,
                entry_type TEXT NOT NULL,
                author TEXT NOT NULL,
                title TEXT NOT NULL,
                year INTEGER NOT NULL,
                publisher TEXT,
                journal TEXT,
                booktitle TEXT,
                volume TEXT,
                pages TEXT
            )
        """)
        self.yhteys.executemany("""
            INSERT INTO "references"
            (id, citekey, entry_type, author, title, year, publisher, journal, booktitle, volume, pages)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, "kirja1", "kirja", "Testi Testinen", "Testauksesta", 2020, "WSOY", None, None, None, None),
            (2, "artikkeli1", "article", "Teppo Testaaja", "Teposta", 1999, None, "Aku Ankka", None, "10", "1-10"),
        ])
        self.yhteys.commit()
        self.varasto = ViiteVarasto(self.yhteys)

    def tearDown(self):
        self.yhteys.close()

    def test_listaa_teokset_palauttaa_kaikki_id_jarjestyksessa(self):
        tulos = self.varasto.listaa_teokset()

        self.assertEqual([r["id"] for r in tulos], [1, 2])
        self.assertEqual(tulos[1]["viiteavain"], "artikkeli1")
        self.assertEqual(tulos[1]["tyyppi"], "article")
        self.assertEqual(tulos[0]["kustantaja"], "WSOY")

    def test_listaa_artikkelit_palauttaa_vain_artikkelit(self):
        tulos = self.varasto.listaa_artikkelit()

        self.assertEqual(len(tulos), 1)
        self.assertEqual(tulos[0]["viiteavain"], "artikkeli1")
        self.assertEqual(tulos[0]["tekijat"], "Teppo Testaaja")
        self.assertNotIn("tyyppi", tulos[0])
        self.assertNotIn("kustantaja", tulos[0])
    
    def test_listaa_artikkelit_palauttaa_tyhjan_listan_kun_artikkeleita_ei_ole(self):
        self.yhteys.execute(
            'DELETE FROM "references" WHERE entry_type = "article"'
        )
        self.yhteys.commit()

        tulos = self.varasto.listaa_artikkelit()

        self.assertEqual(tulos, [])


    def test_listaa_artikkelit_palauttaa_kaikki_artikkelit(self):
        self.yhteys.execute("""
            INSERT INTO "references"
            (citekey, entry_type, author, title, year, journal, volume, pages)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "artikkeli2", "article", "Matti Meikäläinen",
            "Toinen artikkeli", 2000,
            "Testilehti", "1", "11-20"
        ))
        self.yhteys.commit()

        tulos = self.varasto.listaa_artikkelit()

        self.assertEqual(len(tulos), 2)

    def test_lisaa_teos_tallentaa_teoksen(self):
        teos = {
            "viiteavain": "kirja2",
            "tekijat": "Matti Meikäläinen",
            "otsikko": "Uusi teos",
            "vuosi": 2018,
            "kustantaja": ""
        }

        self.varasto.lisaa_teos(teos)

        tulos = self.varasto.listaa_teokset()

        self.assertEqual(len(tulos), 3)
        self.assertEqual(tulos[-1]["viiteavain"], "kirja2")

    def test_lisaa_artikkeli_tallentaa_artikkelin(self):
        artikkeli = {
            "viiteavain": "artikkeli2",
            "tekijat": "Matti Meikäläinen",
            "otsikko": "Uusi artikkeli",
            "vuosi": 2024,
            "journal": "Testilehti",
            "volume": "1",
            "pages": "1-10"
        }

        self.varasto.lisaa_artikkeli(artikkeli)

        tulos = self.varasto.listaa_artikkelit()

        self.assertEqual(len(tulos), 2)
        self.assertEqual(tulos[-1]["viiteavain"], "artikkeli2")

    def test_lisaa_teos_virhe_kun_viiteavain_on_olemassa(self):
        teos = {
            "viiteavain": "kirja1",
            "tekijat": "Joku",
            "otsikko": "Testi",
            "vuosi": 2024,
            "kustantaja": ""
        }

        with self.assertRaises(ValueError):
            self.varasto.lisaa_teos(teos)

class TestViiteVarastoKirjat(unittest.TestCase):
    def setUp(self):
        self.varasto = ViiteVarasto(sqlite3.connect(":memory:"))

    def kirja(self, **muutokset):
        kirja = {
            "viiteavain": "Tervo2022",
            "tekijat": "Tervo, Jari",
            "otsikko": "Ukko",
            "vuosi": 2022,
            "kustantaja": "Otava",
        }
        kirja.update(muutokset)
        return kirja

    def konferenssiviite(self, **muutokset):
        viite = {
            "viiteavain": "Tervo2022",
            "tekijat": "Tervo, Jari",
            "otsikko": "Esimerkkiartikkeli",
            "vuosi": 2022,
            "booktitle": "Proceedings of Example Conference",
            "volume": "10",
            "pages": "15-20",
            "kustantaja": "Example Publisher",
        }
        viite.update(muutokset)
        return viite

    def test_kirja_tallentuu_kustantajan_kanssa(self):
        self.varasto.lisaa_teos(self.kirja())

        teokset = self.varasto.listaa_teokset()

        self.assertEqual(len(teokset), 1)
        self.assertEqual(teokset[0]["kustantaja"], "Otava")
        self.assertEqual(teokset[0]["tyyppi"], "book")

    def test_sama_viiteavain_kahdesti_aiheuttaa_virheen(self):
        self.varasto.lisaa_teos(self.kirja())

        with self.assertRaises(ValueError):
            self.varasto.lisaa_teos(self.kirja(otsikko="Toinen kirja"))

    def test_sama_viiteavain_ei_kelpaaa_eri_viitetyypeille(self):
        self.varasto.lisaa_teos(self.kirja())

        artikkeli = {
            "viiteavain": "Tervo2022",
            "tekijat": "Toinen Tekijä",
            "otsikko": "Artikkeli",
            "vuosi": 2022,
            "journal": "Testilehti",
            "volume": "",
            "pages": ""
        }

        with self.assertRaisesRegex(ValueError, "jo käytössä"):
            self.varasto.lisaa_artikkeli(artikkeli)

        self.assertEqual(len(self.varasto.listaa_teokset()), 1)

    def test_epaonnistunut_tallennus_sailyttaa_alkuperaisen_viitteen(self):
        self.varasto.lisaa_teos(self.kirja())

        with self.assertRaises(ValueError):
            self.varasto.lisaa_teos(
                self.kirja(otsikko="Toinen kirja")
            )

        teokset = self.varasto.listaa_teokset()

        self.assertEqual(len(teokset), 1)
        self.assertEqual(teokset[0]["otsikko"], "Ukko")

    def test_konferenssiviite_tallentuu_oikeilla_tiedoilla(self):
        self.varasto.lisaa_konferenssiviite(self.konferenssiviite())

        teokset = self.varasto.listaa_teokset()

        self.assertEqual(len(teokset), 1)
        self.assertEqual(teokset[0]["tyyppi"], "inproceedings")
        self.assertEqual(
            teokset[0]["booktitle"],
            "Proceedings of Example Conference"
        )
        self.assertEqual(teokset[0]["volume"], "10")
        self.assertEqual(teokset[0]["pages"], "15-20")
        self.assertEqual(teokset[0]["kustantaja"], "Example Publisher")

    def test_konferenssiviite_vapaaehtoiset_kentat_voivat_olla_tyhjia(self):
        self.varasto.lisaa_konferenssiviite(
            self.konferenssiviite(volume="", pages="", kustantaja="")
        )

        teokset = self.varasto.listaa_teokset()

        self.assertEqual(teokset[0]["volume"], "")
        self.assertEqual(teokset[0]["pages"], "")
        self.assertEqual(teokset[0]["kustantaja"], "")

    def test_konferenssiviitteen_kaksoiskappale_aiheuttaa_virheen(self):
        self.varasto.lisaa_konferenssiviite(self.konferenssiviite())

        with self.assertRaisesRegex(ValueError, "jo käytössä"):
            self.varasto.lisaa_konferenssiviite(
                self.konferenssiviite(otsikko="Toinen artikkeli")
            )

        self.assertEqual(len(self.varasto.listaa_teokset()), 1)

class TestViiteVarastoMuokkaus(unittest.TestCase):
    def setUp(self):
        self.varasto = ViiteVarasto(sqlite3.connect(":memory:"))

    def test_hae_viite_palauttaa_viitteen(self):
        self.varasto.lisaa_teos({
            "viiteavain": "testi2024",
            "tekijat": "Testi Tekijä",
            "otsikko": "Testikirja",
            "vuosi": "2024",
            "kustantaja": "Testikustantaja"
        })

        viite = self.varasto.hae_viite(
            "testi2024"
        )

        self.assertIsNotNone(viite)
        self.assertEqual(
            "testi2024",
            viite["citekey"]
        )
        self.assertEqual(
            "Testikirja",
            viite["title"]
        )

    def test_hae_viite_palauttaa_none_jos_ei_loydy(self):
        viite = self.varasto.hae_viite(
            "olemassaolemattomuus"
        )

        self.assertIsNone(viite)

    def test_paivita_viite_paivittaa_tiedot(self):
        self.varasto.lisaa_teos({
            "viiteavain": "vanha",
            "tekijat": "Vanha Tekijä",
            "otsikko": "Vanha Otsikko",
            "vuosi": "2020",
            "kustantaja": "Vanha Kustantaja"
        })

        uusi_viite = {
            "citekey": "uusi",
            "author": "Uusi Tekijä",
            "title": "Uusi Otsikko",
            "year": "2024",
            "publisher": "Uusi Kustantaja",
            "journal": None,
            "booktitle": None,
            "volume": None,
            "pages": None,
        }

        self.varasto.paivita_viite(
            uusi_viite,
            "vanha"
        )

        paivitetty = self.varasto.hae_viite(
            "uusi"
        )

        self.assertEqual(
            "Uusi Tekijä",
            paivitetty["author"]
        )

        self.assertEqual(
            "Uusi Otsikko",
            paivitetty["title"]
        )

        self.assertEqual(
            2024,
            paivitetty["year"]
        )       

    def test_viiteavain_on_olemassa_palauttaa_true(self):
        self.varasto.lisaa_teos({
            "viiteavain": "testi2024",
            "tekijat": "Tekijä",
            "otsikko": "Kirja",
            "vuosi": "2024",
            "kustantaja": ""
        })

        self.assertTrue(
            self.varasto.viiteavain_on_olemassa(
                "testi2024"
            )
        )

    def test_viiteavain_on_olemassa_palauttaa_false(self):
        self.assertFalse(
            self.varasto.viiteavain_on_olemassa(
                "ei_ole"
            )
        )        

    def test_hae_viitteen_tagit_palauttaa_tagit(self):
        self.varasto.lisaa_teos({
            "viiteavain": "testi2024",
            "tekijat": "Tekijä",
            "otsikko": "Kirja",
            "vuosi": "2024",
            "kustantaja": ""
        })

        self.varasto.lisaa_tagi(
            "testi2024",
            "python"
        )

        self.varasto.lisaa_tagi(
            "testi2024",
            "tekoaly"
        )

        tagit = self.varasto.hae_viitteen_tagit(
            "testi2024"
        )

        self.assertEqual(
            ["python", "tekoaly"],
            tagit
        )


    def test_hae_viitteen_tagit_palauttaa_tyhjan_listan(self):
        self.varasto.lisaa_teos({
            "viiteavain": "testi2024",
            "tekijat": "Tekijä",
            "otsikko": "Kirja",
            "vuosi": "2024",
            "kustantaja": ""
        })

        tagit = self.varasto.hae_viitteen_tagit(
            "testi2024"
        )

        self.assertEqual([], tagit)

    def test_poista_viitteen_tagit_poistaa_kaikki_tagit(self):
        self.varasto.lisaa_teos({
            "viiteavain": "testi2024",
            "tekijat": "Tekijä",
            "otsikko": "Kirja",
            "vuosi": "2024",
            "kustantaja": ""
        })

        self.varasto.lisaa_tagi(
            "testi2024",
            "python"
        )

        self.varasto.lisaa_tagi(
            "testi2024",
            "tekoaly"
        )

        self.varasto.poista_viitteen_tagit(
            "testi2024"
        )

        tagit = self.varasto.hae_viitteen_tagit(
            "testi2024"
        )

        self.assertEqual([], tagit)

if __name__ == "__main__":
    unittest.main()