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
                "\n0 Lopeta"
            )
            valinta = self.syote_tulostus.lue("Valinta: ").strip()

            if valinta == "0":
                return
            if valinta == "1":
                self.lisaa_teos()
            elif valinta == "2":
                self.lisaa_artikkeli()
            elif valinta == "3":
                self.lisaa_konferenssiviite()
            elif valinta == "4":
                self.listaa_teokset()
            elif valinta == "5":
                self.tallenna_bibtex()
            elif valinta == "6":
                self.poista_viite()
            elif valinta == "7":
                self.hae_viitteet()
            elif valinta == "8":
                self.lisaa_tagi()
            elif valinta == "9":
                self.hae_tagilla()
            else:
                self.syote_tulostus.kirjoita(
                    "Valitse 1, 2, 3, 4, 5, 6, 7, 8, 9 tai 0."
                )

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
