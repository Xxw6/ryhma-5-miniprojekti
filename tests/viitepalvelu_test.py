import unittest
from palvelu import ViitePalvelu


class ViiteVarastoStub:
    def __init__(self):
        self.teokset = []

    def lisaa_teos(self, teos):
        self.teokset.append(teos)

    def lisaa_artikkeli(self, artikkeli):
        self.teokset.append(artikkeli)

    def lisaa_konferenssiviite(self, konferenssiviite):
        self.teokset.append(konferenssiviite)

    def listaa_teokset(self):
        return self.teokset


class TestViitePalvelu(unittest.TestCase):
    def setUp(self):
        self.varasto = ViiteVarastoStub()
        self.palvelu = ViitePalvelu(self.varasto)

    def teos(self, **muutokset):
        teos = {
            "viiteavain": "Tervo22",
            "tekijat": "Tervo Jari",
            "otsikko": "Ukko",
            "vuosi": "2022",
        }
        teos.update(muutokset)
        return teos

    def test_kelvollinen_teos_tallentuu_varastoon(self):
        self.palvelu.lisaa_teos(self.teos())

        self.assertEqual(len(self.varasto.teokset), 1)
        self.assertEqual(self.varasto.teokset[0]["otsikko"], "Ukko")

    def test_vuosi_muutetaan_kokonaisluvuksi(self):
        self.palvelu.lisaa_teos(self.teos())

        self.assertEqual(self.varasto.teokset[0]["vuosi"], 2022)

    def test_kenttien_ylimaaraiset_valilyonnit_poistetaan(self):
        self.palvelu.lisaa_teos(self.teos(otsikko="  Ukko  "))

        self.assertEqual(self.varasto.teokset[0]["otsikko"], "Ukko")

    def test_tyhja_kentta_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_teos(self.teos(tekijat=""))

        self.assertEqual(self.varasto.teokset, [])

    def test_vuosi_joka_ei_ole_luku_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_teos(self.teos(vuosi="kaksituhatta"))

    def test_vuosi_alueen_ulkopuolella_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_teos(self.teos(vuosi="0"))

    def test_listaus_palauttaa_varaston_teokset(self):
        self.palvelu.lisaa_teos(self.teos())

        self.assertEqual(len(self.palvelu.listaa_teokset()), 1)


    def artikkeli(self, **muutokset):
        tiedot = {
            "viiteavain": "Tervo22",
            "tekijat": "Tervo Jari",
            "otsikko": "Ukko",
            "journal": "Tieteellinen julkaisu",
            "vuosi": "2022",
            "volume": "10",
            "pages": "15-20",
        }
        tiedot.update(muutokset)
        return tiedot

    def test_kelvollinen_artikkeli_tallentuu_varastoon(self):
        self.palvelu.lisaa_artikkeli(self.artikkeli())

        self.assertEqual(len(self.varasto.teokset), 1)
        self.assertEqual(
            self.varasto.teokset[0]["journal"],
            "Tieteellinen julkaisu"
        )

    def test_artikkelin_vuosi_muutetaan_kokonaisluvuksi(self):
        self.palvelu.lisaa_artikkeli(self.artikkeli())

        self.assertEqual(self.varasto.teokset[0]["vuosi"], 2022)

    def test_artikkelin_pakollinen_kentta_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_artikkeli(self.artikkeli(journal=""))

    def test_artikkelin_vapaaehtoiset_kentat_voivat_olla_tyhjia(self):
        self.palvelu.lisaa_artikkeli(
            self.artikkeli(volume="", pages="")
        )

        self.assertEqual(self.varasto.teokset[0]["volume"], "")
        self.assertEqual(self.varasto.teokset[0]["pages"], "")

    def test_artikkelin_virheellinen_vuosi_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_artikkeli(
                self.artikkeli(vuosi="virhe")
            )

    def test_artikkelin_vuosi_alueen_ulkopuolella_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_artikkeli(
                self.artikkeli(vuosi="10000")
            )

    def test_kustantaja_tallentuu(self):
        self.palvelu.lisaa_teos(self.teos(kustantaja="Otava"))

        self.assertEqual(self.varasto.teokset[0]["kustantaja"], "Otava")

    def test_kustantaja_on_vapaaehtoinen(self):
        self.palvelu.lisaa_teos(self.teos())

        self.assertEqual(self.varasto.teokset[0]["kustantaja"], "")

    def test_viiteavain_muodostetaan_automaattisesti(self):
        teos = self.teos(tekijat="Tervo, Jari", vuosi="2022")
        del teos["viiteavain"]

        viiteavain = self.palvelu.lisaa_teos(teos)

        self.assertEqual(viiteavain, "Tervo2022")
        self.assertEqual(self.varasto.teokset[0]["viiteavain"], "Tervo2022")
        
    def test_yhdysmerkki_sukunimessa_hyvaksytaan(self):
      teos = self.teos(tekijat="Smith-Jones, Ann")
      del teos["viiteavain"]

      viiteavain = self.palvelu.lisaa_teos(teos)

      self.assertEqual(viiteavain, "SmithJones2022")

    def test_samat_viiteavaimet_muodostuvat_yksilollisiksi(self):
        eka = self.teos()
        toka = self.teos()
        kolmas = self.teos()

        del eka["viiteavain"]
        del toka["viiteavain"]
        del kolmas["viiteavain"]

        eka_avain = self.palvelu.lisaa_teos(eka)
        toka_avain = self.palvelu.lisaa_teos(toka)
        kolmas_avain = self.palvelu.lisaa_teos(kolmas)

        self.assertEqual(eka_avain, "Jari2022")
        self.assertEqual(toka_avain, "Jari2022a")
        self.assertEqual(kolmas_avain, "Jari2022b")

    def test_haku_loytaa_tekijan_perusteella(self):
        self.palvelu.lisaa_teos(
            self.teos(tekijat="Tervo Jari")
        )

        tulokset = self.palvelu.hae_viitteet(tekija="tervo")

        self.assertEqual(len(tulokset), 1)
        self.assertEqual(tulokset[0]["tekijat"], "Tervo Jari")

    def test_haku_loytaa_vuoden_perusteella(self):
        eka = self.teos(vuosi="2021")
        toka = self.teos(vuosi="2022", tekijat="Niemi Sari")

        del eka["viiteavain"]
        del toka["viiteavain"]

        self.palvelu.lisaa_teos(eka)
        self.palvelu.lisaa_teos(toka)

        tulokset = self.palvelu.hae_viitteet(vuosi="2022")

        self.assertEqual(len(tulokset), 1)
        self.assertEqual(tulokset[0]["vuosi"], 2022)

    def test_haku_loytaa_kustantajan_perusteella(self):
        self.palvelu.lisaa_teos(
            self.teos(kustantaja="Otava")
        )

        tulokset = self.palvelu.hae_viitteet(julkaisu="otava")

        self.assertEqual(len(tulokset), 1)

    def test_haku_loytaa_artikkelin_julkaisun_perusteella(self):
        self.palvelu.lisaa_artikkeli(
            self.artikkeli(journal="Tieteellinen julkaisu")
        )

        tulokset = self.palvelu.hae_viitteet(
            julkaisu="tieteellinen"
        )

        self.assertEqual(len(tulokset), 1)

    def test_haku_yhdistaa_useita_ehtoja(self):
        eka = self.teos(
            tekijat="Tervo Jari",
            vuosi="2022",
            kustantaja="Otava"
        )
        toka = self.teos(
            tekijat="Tervo Jari",
            vuosi="2021",
            kustantaja="Otava"
        )

        del eka["viiteavain"]
        del toka["viiteavain"]

        self.palvelu.lisaa_teos(eka)
        self.palvelu.lisaa_teos(toka)

        tulokset = self.palvelu.hae_viitteet(
            tekija="Tervo",
            vuosi="2022",
            julkaisu="Otava"
        )

        self.assertEqual(len(tulokset), 1)
        self.assertEqual(tulokset[0]["vuosi"], 2022)

    def test_haku_ilman_tuloksia_palauttaa_tyhjan_listan(self):
        self.palvelu.lisaa_teos(self.teos())

        tulokset = self.palvelu.hae_viitteet(
            tekija="Loytymattoman"
        )

        self.assertEqual(tulokset, [])

    def test_haku_ilman_ehtoja_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.hae_viitteet()

    def test_haku_virheellisella_vuodella_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.hae_viitteet(vuosi="kaksituhatta")
    def test_manuaalinen_viiteavain_tallennetaan(self):
        viiteavain = self.palvelu.lisaa_teos(
            self.teos(viiteavain="OmaAvain2022")
        )

        self.assertEqual(viiteavain, "OmaAvain2022")
        self.assertEqual(
            self.varasto.teokset[0]["viiteavain"],
            "OmaAvain2022"
        )

    def test_tyhjalla_viiteavaimella_muodostetaan_automaattinen(self):
        viiteavain = self.palvelu.lisaa_teos(
            self.teos(viiteavain="")
        )

        self.assertEqual(viiteavain, "Jari2022")

    def test_manuaalinen_viiteavain_saa_olla_artikkelilla(self):
        viiteavain = self.palvelu.lisaa_artikkeli(
            self.artikkeli(viiteavain="Artikkeli2022")
        )

        self.assertEqual(viiteavain, "Artikkeli2022")

    def test_artikkelin_tyhjalla_viiteavaimella_muodostetaan_automaattinen(self):
        viiteavain = self.palvelu.lisaa_artikkeli(
            self.artikkeli(viiteavain="")
        )

        self.assertEqual(viiteavain, "Jari2022")

    def test_manuaalinen_kaksoiskappale_hylataan(self):
        self.palvelu.lisaa_teos(
            self.teos(viiteavain="OmaAvain")
        )

        with self.assertRaisesRegex(ValueError, "jo käytössä"):
            self.palvelu.lisaa_artikkeli(
                self.artikkeli(viiteavain="OmaAvain")
            )

        self.assertEqual(len(self.varasto.teokset), 1)

    def test_manuaalinen_viiteavain_jossa_erikoismerkki_hylataan(self):
        with self.assertRaisesRegex(ValueError, "erikoismerkkejä"):
            self.palvelu.lisaa_teos(
                self.teos(viiteavain="Oma_Avain")
            )

        self.assertEqual(self.varasto.teokset, [])

    def test_automaattinen_avain_ei_ohita_manuaalisesti_varattua(self):
        self.palvelu.lisaa_teos(
            self.teos(viiteavain="Jari2022")
        )

        viiteavain = self.palvelu.lisaa_teos(
            self.teos(viiteavain="")
        )

        self.assertEqual(viiteavain, "Jari2022a")

    def test_automaattinen_viiteavain_toimii_yli_26_suffiksilla(self):
        perusavain = "Jari2022"

        self.varasto.teokset.extend(
            {"viiteavain": perusavain + liite}
            for liite in (
                [""] +
                [chr(kirjain) for kirjain in range(ord("a"), ord("z") + 1)] +
                ["aa"]
            )
        )

        viiteavain = self.palvelu.lisaa_teos(
            self.teos(viiteavain="")
        )

        self.assertEqual(viiteavain, "Jari2022ab")

    def konferenssiviite(self, **muutokset):
        tiedot = {
            "viiteavain": "Tervo2022",
            "tekijat": "Tervo, Jari",
            "otsikko": "Esimerkkiartikkeli",
            "booktitle": "Proceedings of Example Conference",
            "vuosi": "2022",
            "volume": "10",
            "pages": "15-20",
            "kustantaja": "Example Publisher",
        }
        tiedot.update(muutokset)
        return tiedot

    def test_kelvollinen_konferenssiviite_tallentuu_varastoon(self):
        self.palvelu.lisaa_konferenssiviite(self.konferenssiviite())

        self.assertEqual(len(self.varasto.teokset), 1)
        self.assertEqual(
            self.varasto.teokset[0]["booktitle"],
            "Proceedings of Example Conference"
        )

    def test_konferenssiviitteen_vuosi_muutetaan_kokonaisluvuksi(self):
        self.palvelu.lisaa_konferenssiviite(self.konferenssiviite())

        self.assertEqual(self.varasto.teokset[0]["vuosi"], 2022)

    def test_konferenssiviitteen_pakollinen_kentta_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_konferenssiviite(
                self.konferenssiviite(booktitle="")
            )

        self.assertEqual(self.varasto.teokset, [])

    def test_konferenssiviitteen_vapaaehtoiset_kentat_voivat_olla_tyhjia(self):
        self.palvelu.lisaa_konferenssiviite(
            self.konferenssiviite(volume="", pages="", kustantaja="")
        )

        self.assertEqual(self.varasto.teokset[0]["volume"], "")
        self.assertEqual(self.varasto.teokset[0]["pages"], "")
        self.assertEqual(self.varasto.teokset[0]["kustantaja"], "")

    def test_konferenssiviitteen_virheellinen_vuosi_aiheuttaa_virheen(self):
        with self.assertRaises(ValueError):
            self.palvelu.lisaa_konferenssiviite(
                self.konferenssiviite(vuosi="virhe")
            )

    def test_konferenssiviitteen_viiteavain_muodostetaan_automaattisesti(self):
        tiedot = self.konferenssiviite()
        del tiedot["viiteavain"]

        viiteavain = self.palvelu.lisaa_konferenssiviite(tiedot)

        self.assertEqual(viiteavain, "Tervo2022")
        self.assertEqual(
            self.varasto.teokset[0]["viiteavain"],
            "Tervo2022"
        )

class KoeVarasto:
    def __init__(self):
        self.haettu_viiteavain = None
        self.paivitetty_viite = None
        self.paivitetty_alkuperainen = None
        self.poistettu_viiteavain = None

    def hae_viite(self, viiteavain):
        self.haettu_viiteavain = viiteavain
        return {"citekey": viiteavain}

    def paivita_viite(self, viite, alkuperainen_viiteavain):
        self.paivitetty_viite = viite
        self.paivitetty_alkuperainen = alkuperainen_viiteavain

    def viiteavain_on_olemassa(self, viiteavain):
        return viiteavain == "olemassa"

    def hae_viitteen_tagit(self, viiteavain):
        return ["python", "tekoaly"]

    def poista_viitteen_tagit(self, viiteavain):
        self.poistettu_viiteavain = viiteavain

    def test_hae_viite_palauttaa_varaston_paluuarvon(self):
        varasto = KoeVarasto()
        palvelu = ViitePalvelu(varasto)

        viite = palvelu.hae_viite("testi")

        self.assertEqual("testi", viite["citekey"])
        self.assertEqual("testi", varasto.haettu_viiteavain)

    def test_paivita_viite_valittaa_tiedot_varastolle(self):
        varasto = KoeVarasto()
        palvelu = ViitePalvelu(varasto)

        viite = {
            "citekey": "uusi"
        }

        palvelu.paivita_viite(
            viite,
            "vanha"
        )

        self.assertEqual(
            viite,
            varasto.paivitetty_viite
        )

        self.assertEqual(
            "vanha",
            varasto.paivitetty_alkuperainen
        )

    def test_viiteavain_on_olemassa(self):
        varasto = KoeVarasto()
        palvelu = ViitePalvelu(varasto)

        self.assertTrue(
            palvelu.viiteavain_on_olemassa(
                "olemassa"
            )
        )


    def test_viiteavainta_ei_ole(self):
        varasto = KoeVarasto()
        palvelu = ViitePalvelu(varasto)

        self.assertFalse(
            palvelu.viiteavain_on_olemassa(
                "ei_olemassa"
            )
        )

    def test_hae_viitteen_tagit_palauttaa_tagit(self):
        varasto = KoeVarasto()
        palvelu = ViitePalvelu(varasto)

        tagit = palvelu.hae_viitteen_tagit(
            "testi"
        )

        self.assertEqual(
            ["python", "tekoaly"],
            tagit
        )

class KoePalvelu(ViitePalvelu):
    def __init__(self, varasto):
        super().__init__(varasto)
        self.lisatyt_tagit = []

    def lisaa_tagi(self, viiteavain, tagi):
        self.lisatyt_tagit.append(
            (viiteavain, tagi)
        )

    def test_paivita_viitteen_tagit_poistaa_vanhat_ja_lisaa_uudet(self):
        varasto = KoeVarasto()
        palvelu = KoePalvelu(varasto)

        palvelu.paivita_viitteen_tagit(
            "testi",
            ["python", "tekoaly"]
        )

        self.assertEqual(
            "testi",
            varasto.poistettu_viiteavain
        )

        self.assertEqual(
            [
                ("testi", "python"),
                ("testi", "tekoaly"),
            ],
            palvelu.lisatyt_tagit
        )        

    def test_paivita_viitteen_tagit_tyhjalla_listalla(self):
        varasto = KoeVarasto()
        palvelu = KoePalvelu(varasto)

        palvelu.paivita_viitteen_tagit(
            "testi",
            []
        )

        self.assertEqual(
            "testi",
            varasto.poistettu_viiteavain
        )

        self.assertEqual(
            [],
            palvelu.lisatyt_tagit
        )
