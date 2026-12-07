from contextlib import closing
from pathlib import Path
import sqlite3

from tietokanta import ViiteVarasto
from palvelu import ViitePalvelu
from bibtex import muodosta_bibtex


class SyoteTulostus:

    def lue(self, kysymys):
        return input(kysymys)

    def kirjoita(self, teksti):
        print(teksti)


class Sovellus:
    def __init__(self, palvelu, syote_tulostus):
        self.palvelu = palvelu
        self.syote_tulostus = syote_tulostus

    def kaynnista(self):
        while True:
            self.syote_tulostus.kirjoita(
                "\n1 Lisää kirjaviite"
                "\n2 Lisää artikkeliviite"
                "\n3 Lisää konferenssiviite"
                "\n4 Listaa teokset"
                "\n5 Tallenna BibTeX-tiedostoksi"
                "\n6 Poista viite"
                "\n7 Hae viitteitä"
                "\n8 Lisää tagi viitteeseen"
                "\n9 Hae tagilla"
                "\n10 Listaa tagit"
                "\n11 Muokkaa viitettä"
                "\n12 Aseta viitteen kategoria"
                "\n13 Listaa viitteet kategorialla"
                "\n14 Listaa kategoriat"
                "\n0 Lopeta"
            )
            valinta = self.syote_tulostus.lue("Valinta: ").strip()

            if valinta == "0":
                return

            toiminto = self._toiminnot().get(valinta)
            if toiminto:
                toiminto()
            else:
                self.syote_tulostus.kirjoita(
                    "Valitse 1–14 tai 0."
                )

    def _toiminnot(self):
        return {
            "1": self.lisaa_teos,
            "2": self.lisaa_artikkeli,
            "3": self.lisaa_konferenssiviite,
            "4": self.listaa_teokset,
            "5": self.tallenna_bibtex,
            "6": self.poista_viite,
            "7": self.hae_viitteet,
            "8": self.lisaa_tagi,
            "9": self.hae_tagilla,
            "10": self.listaa_tagit,
            "11": self.muokkaa_viitetta,
            "12": self.aseta_kategoria,
            "13": self.hae_kategorialla,
            "14": self.listaa_kategoriat,
        }

    def lisaa_teos(self):
        teos = {
            "viiteavain": self.syote_tulostus.lue(
                "Viiteavain (jätä tyhjäksi automaattista muodostamista varten): "
            ),
            "tekijat": self.syote_tulostus.lue("Tekijät: "),
            "otsikko": self.syote_tulostus.lue("Teoksen nimi: "),
            "vuosi": self.syote_tulostus.lue("Julkaisuvuosi: "),
            "kustantaja": self.syote_tulostus.lue(
                "Kustantaja (vapaaehtoinen): "
            ),
        }
        try:
            viiteavain = self.palvelu.lisaa_teos(teos)
            self.syote_tulostus.kirjoita(
                f"Teos tallennettu viiteavaimella {viiteavain}."
            )
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))

    def lisaa_artikkeli(self):
        artikkeli = {
            "viiteavain": self.syote_tulostus.lue(
                "Viiteavain (jätä tyhjäksi automaattista muodostamista varten): "
            ),
            "tekijat": self.syote_tulostus.lue("Tekijät: "),
            "otsikko": self.syote_tulostus.lue("Artikkelin otsikko: "),
            "journal": self.syote_tulostus.lue("Julkaisun nimi (journal): "),
            "vuosi": self.syote_tulostus.lue("Julkaisuvuosi: "),
            "volume": self.syote_tulostus.lue(
                "Vuosikerta (volume, vapaaehtoinen): "
            ),
            "pages": self.syote_tulostus.lue(
                "Sivut (pages, vapaaehtoinen): "
            ),
        }
        try:
            viiteavain = self.palvelu.lisaa_artikkeli(artikkeli)
            self.syote_tulostus.kirjoita(
                f"Artikkeliviite tallennettu viiteavaimella {viiteavain}."
            )
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))

    def lisaa_konferenssiviite(self):
        konferenssiviite = {
            "viiteavain": self.syote_tulostus.lue(
                "Viiteavain (jätä tyhjäksi automaattista muodostamista varten): "
            ),
            "tekijat": self.syote_tulostus.lue("Tekijät: "),
            "otsikko": self.syote_tulostus.lue("Artikkelin otsikko: "),
            "booktitle": self.syote_tulostus.lue(
                "Konferenssijulkaisun nimi (booktitle): "
            ),
            "vuosi": self.syote_tulostus.lue("Julkaisuvuosi: "),
            "volume": self.syote_tulostus.lue(
                "Vuosikerta (volume, vapaaehtoinen): "
            ),
            "pages": self.syote_tulostus.lue(
                "Sivut (pages, vapaaehtoinen): "
            ),
            "kustantaja": self.syote_tulostus.lue(
                "Kustantaja (publisher, vapaaehtoinen): "
            ),
        }

        try:
            viiteavain = self.palvelu.lisaa_konferenssiviite(
                konferenssiviite
            )
            self.syote_tulostus.kirjoita(
                f"Konferenssiviite tallennettu viiteavaimella {viiteavain}."
            )
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))

    def listaa_teokset(self):
        teokset = self.palvelu.listaa_teokset()

        if not teokset:
            self.syote_tulostus.kirjoita("Ei tallennettuja teoksia.")
            return

        for teos in teokset:
            if teos["tyyppi"] == "article":
                kuvaus = teos["journal"]
            elif teos["tyyppi"] == "inproceedings":
                kuvaus = teos["booktitle"]
            else:
                kuvaus = teos.get("kustantaja", "")

            self.syote_tulostus.kirjoita(
                f"[{teos['viiteavain']}] {teos['tekijat']}: "
                f"{teos['otsikko']} ({teos['vuosi']}). "
                f"{kuvaus}"
            )

    def tallenna_bibtex(self):
        teokset = self.palvelu.listaa_teokset()
        if not teokset:
            self.syote_tulostus.kirjoita("Ei tallennettuja teoksia.")
            return

        nimi = self.syote_tulostus.lue(
            "Tiedoston nimi (references.bib): "
        ).strip()
        polku = Path(nimi or "references.bib")
        polku.write_text(muodosta_bibtex(teokset), encoding="utf-8")
        self.syote_tulostus.kirjoita(
            f"BibTeX tallennettu: {polku.resolve()}"
        )

    def poista_viite(self):
        viiteavain = self.syote_tulostus.lue(
            "Poistettavan viitteen viiteavain: "
        )
        try:
            self.palvelu.poista_viite(viiteavain)
            self.syote_tulostus.kirjoita(
                f"Viite {viiteavain.strip()} poistettu."
            )
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))


    def hae_viitteet(self):
        tekija = self.syote_tulostus.lue(
            "Tekija (vapaaehtoinen): "
        )
        vuosi = self.syote_tulostus.lue(
            "Julkaisuvuosi (vapaaehtoinen): "
        )
        julkaisu = self.syote_tulostus.lue(
            "Julkaisija tai julkaisun nimi (vapaaehtoinen): "
        )

        try:
            tulokset = self.palvelu.hae_viitteet(
                tekija=tekija,
                vuosi=vuosi,
                julkaisu=julkaisu
            )
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))
            return

        if not tulokset:
            self.syote_tulostus.kirjoita(
                "Ei hakutuloksia."
            )
            return

        for viite in tulokset:
            if viite["tyyppi"] == "article":
                kuvaus = viite["journal"]
            elif viite["tyyppi"] == "inproceedings":
                kuvaus = viite["booktitle"]
            else:
                kuvaus = viite.get("kustantaja", "")

            self.syote_tulostus.kirjoita(
                f"[{viite['viiteavain']}] "
                f"{viite['tekijat']}: "
                f"{viite['otsikko']} ({viite['vuosi']}). "
                f"{kuvaus}"
            )
    def lisaa_tagi(self):
        viiteavain = self.syote_tulostus.lue("Viiteavain: ")
        tagi = self.syote_tulostus.lue("Tagi: ")
        try:
            lisatty = self.palvelu.lisaa_tagi(viiteavain, tagi)
            viesti = "Tagi lisätty." if lisatty else "Tagi on jo liitetty viitteeseen."
            self.syote_tulostus.kirjoita(viesti)
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))

    def hae_tagilla(self):
        tagi = self.syote_tulostus.lue("Haettava tagi: ")

        try:
            tulokset = self.palvelu.hae_tagilla(tagi)
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))
            return

        if not tulokset:
            self.syote_tulostus.kirjoita("Ei hakutuloksia.")
            return

        for viite in tulokset:
            self.syote_tulostus.kirjoita(
                f"[{viite['viiteavain']}] {viite['tekijat']}: "
                f"{viite['otsikko']} ({viite['vuosi']})."
            )

    def listaa_tagit(self):
        tagit = self.palvelu.listaa_tagit()
        if not tagit:
            self.syote_tulostus.kirjoita("Ei tageja.")
            return

        for tagi in tagit:
            sana = "viite" if tagi["maara"] == 1 else "viitettä"
            self.syote_tulostus.kirjoita(f"{tagi['nimi']}: {tagi['maara']} {sana}")

    def lue_oletuksella(
        self,
        kysymys,
        oletus
    ):
        arvo = self.syote_tulostus.lue(
            f"{kysymys} [{oletus}]: "
        ).strip()

        return arvo if arvo else oletus

    def muokkaa_viitetta(self):
        viiteavain = self.syote_tulostus.lue(
            "Muokattavan viitteen viiteavain: "
        ).strip()

        viite = self.palvelu.hae_viite(
            viiteavain
        )

        if not viite:
            self.syote_tulostus.kirjoita(
                f"Viitettä '{viiteavain}' ei löytynyt."
            )
            return

        alkuperainen_viiteavain = viite["citekey"]

        tagit = self.palvelu.hae_viitteen_tagit(
            alkuperainen_viiteavain
        )

        uusi_viite = {
            "entry_type": viite["entry_type"],
            "citekey": self.lue_oletuksella(
                "Viiteavain",
                viite["citekey"]
            ),
            "author": self.lue_oletuksella(
                "Tekijät",
                viite["author"]
            ),
            "title": self.lue_oletuksella(
                "Otsikko",
                viite["title"]
            ),
            "year": self.lue_oletuksella(
                "Vuosi",
                viite["year"]
            ),
        }

        if viite["entry_type"] == "book":
            uusi_viite["publisher"] = (
                self.lue_oletuksella(
                    "Kustantaja",
                    viite.get(
                        "publisher",
                        ""
                    )
                )
            )

        elif viite["entry_type"] == "article":
            uusi_viite["journal"] = (
                self.lue_oletuksella(
                    "Journal",
                    viite.get(
                        "journal",
                        ""
                    )
                )
            )

            uusi_viite["volume"] = (
                self.lue_oletuksella(
                    "Volume",
                    viite.get(
                        "volume",
                        ""
                    )
                )
            )

            uusi_viite["pages"] = (
                self.lue_oletuksella(
                    "Sivut",
                    viite.get(
                        "pages",
                        ""
                    )
                )
            )

        elif viite["entry_type"] == "inproceedings":
            uusi_viite["booktitle"] = (
                self.lue_oletuksella(
                    "Booktitle",
                    viite.get(
                        "booktitle",
                        ""
                    )
                )
            )

            uusi_viite["volume"] = (
                self.lue_oletuksella(
                    "Volume",
                    viite.get(
                        "volume",
                        ""
                    )
                )
            )

            uusi_viite["pages"] = (
                self.lue_oletuksella(
                    "Sivut",
                    viite.get(
                        "pages",
                        ""
                    )
                )
            )

            uusi_viite["publisher"] = (
                self.lue_oletuksella(
                    "Kustantaja",
                    viite.get(
                        "publisher",
                        ""
                    )
                )
            )

        uudet_tagit = self.lue_oletuksella(
            "Tagit (pilkulla erotettuna)",
            ", ".join(tagit)
        )

        if (
            uusi_viite["citekey"]
            != alkuperainen_viiteavain
            and self.palvelu.viiteavain_on_olemassa(
                uusi_viite["citekey"]
            )
        ):
            self.syote_tulostus.kirjoita(
                "Viiteavain on jo käytössä."
            )
            return

        self.palvelu.paivita_viite(
            uusi_viite,
            alkuperainen_viiteavain
        )

        self.palvelu.paivita_viitteen_tagit(
            uusi_viite["citekey"],
            [
                tagi.strip()
                for tagi in uudet_tagit.split(",")
                if tagi.strip()
            ]
        )

        self.syote_tulostus.kirjoita(
            f"Viite {uusi_viite['citekey']} päivitetty."
        )

    def aseta_kategoria(self):
        viiteavain = self.syote_tulostus.lue("Viiteavain: ")
        kategoria = self.syote_tulostus.lue("Kategoria (uusi tai olemassa oleva nimi): ")
        try:
            self.palvelu.aseta_kategoria(viiteavain, kategoria)
            self.syote_tulostus.kirjoita("Kategoria asetettu.")
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))

    def hae_kategorialla(self):
        kategoria = self.syote_tulostus.lue("Haettava kategoria: ")
        try:
            viitteet = self.palvelu.hae_kategorialla(kategoria)
        except ValueError as virhe:
            self.syote_tulostus.kirjoita(str(virhe))
            return
        if not viitteet:
            self.syote_tulostus.kirjoita("Ei viitteitä tässä kategoriassa.")
        for viite in viitteet:
            self.syote_tulostus.kirjoita(
                f"[{viite['viiteavain']}] {viite['tekijat']}: "
                f"{viite['otsikko']} ({viite['vuosi']})."
            )

    def listaa_kategoriat(self):
        kategoriat = self.palvelu.listaa_kategoriat()
        if not kategoriat:
            self.syote_tulostus.kirjoita("Ei kategorioita.")
        for kategoria in kategoriat:
            self.syote_tulostus.kirjoita(kategoria)


def paaohjelma():
    tietokantapolku = Path(__file__).resolve().parent / "references.db"
    try:
        with closing(sqlite3.connect(tietokantapolku)) as yhteys:
            varasto = ViiteVarasto(yhteys)
            palvelu = ViitePalvelu(varasto)
            Sovellus(palvelu, SyoteTulostus()).kaynnista()
    except (EOFError, KeyboardInterrupt):
        print("\nLopetetaan.")
    except sqlite3.Error as virhe:
        print(f"Tietokantavirhe: {virhe}")


if __name__ == "__main__":
    paaohjelma()
