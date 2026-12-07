from viite import Viite


class ViitePalvelu:
    def __init__(self, varasto):
        self.varasto = varasto

    def _validoi_tiedot(self, tiedot, pakolliset):
        tiedot = {
            avain: arvo.strip()
            for avain, arvo in tiedot.items()
        }

        if not all(tiedot.get(avain) for avain in pakolliset):
            raise ValueError("Täytä kaikki pakolliset kentät.")

        try:
            vuosi = int(tiedot["vuosi"])
        except ValueError as virhe:
            raise ValueError(
                "Vuoden pitää olla kokonaisluku 1–9999."
            ) from virhe

        if not 1 <= vuosi <= 9999:
            raise ValueError("Vuoden pitää olla kokonaisluku 1–9999.")

        tiedot["vuosi"] = vuosi
        return tiedot

    def _muodosta_viiteavain(self, viite):
        olemassa_olevat = {
            teos["viiteavain"]
            for teos in self.varasto.listaa_teokset()
        }

        perusavain = viite.viiteavain
        suffiksi = 0

        while True:
            liite = ""
            numero = suffiksi

            while numero > 0:
                numero, jaannos = divmod(numero - 1, 26)
                liite = chr(ord("a") + jaannos) + liite

            viiteavain = f"{perusavain}{liite}"

            if viiteavain not in olemassa_olevat:
                return viiteavain

            suffiksi += 1

    def _tallenna_viite(self, tiedot, tyyppi):
        viite = Viite(
            tiedot["tekijat"],
            tiedot["otsikko"],
            tiedot["vuosi"],
            tiedot.get("kustantaja", ""),
            tiedot.get("viiteavain")
        )

        if tiedot.get("viiteavain", "").strip():
            viiteavain = viite.viiteavain
            olemassa_olevat = {
                teos["viiteavain"]
                for teos in self.varasto.listaa_teokset()
            }

            if viiteavain in olemassa_olevat:
                raise ValueError("Viiteavain on jo käytössä.")
        else:
            viiteavain = self._muodosta_viiteavain(viite)

        tiedot["viiteavain"] = viiteavain

        if tyyppi == "book":
            self.varasto.lisaa_teos(tiedot)
        elif tyyppi == "article":
            self.varasto.lisaa_artikkeli(tiedot)
        elif tyyppi == "inproceedings":
            self.varasto.lisaa_konferenssiviite(tiedot)

        return viiteavain


    def lisaa_teos(self, teos):
        teos.setdefault("kustantaja", "")

        teos = self._validoi_tiedot(
            teos,
            ("tekijat", "otsikko", "vuosi")
        )

        return self._tallenna_viite(teos, "book")

    def lisaa_artikkeli(self, artikkeli):
        artikkeli.setdefault("volume", "")
        artikkeli.setdefault("pages", "")

        artikkeli = self._validoi_tiedot(
            artikkeli,
            ("tekijat", "otsikko", "journal", "vuosi")
        )

        return self._tallenna_viite(artikkeli, "article")


    def lisaa_konferenssiviite(self, konferenssiviite):
        konferenssiviite.setdefault("volume", "")
        konferenssiviite.setdefault("pages", "")
        konferenssiviite.setdefault("kustantaja", "")

        konferenssiviite = self._validoi_tiedot(
            konferenssiviite,
            ("tekijat", "otsikko", "booktitle", "vuosi")
        )

        return self._tallenna_viite(konferenssiviite, "inproceedings")


    def poista_viite(self, viiteavain):
        viiteavain = viiteavain.strip()
        if not viiteavain:
            raise ValueError("Anna poistettavan viitteen viiteavain.")
        if not self.varasto.poista_viite(viiteavain):
            raise ValueError(f"Viiteavainta {viiteavain} ei löytynyt.")

    def listaa_teokset(self):
        return self.varasto.listaa_teokset()

    def listaa_artikkelit(self):
        return self.varasto.listaa_artikkelit()

    def hae_viitteet(self, tekija="", vuosi="", julkaisu=""):
        tekija = str(tekija or "").strip().casefold()
        vuosi = str(vuosi or "").strip()
        julkaisu = str(julkaisu or "").strip().casefold()

        if not any((tekija, vuosi, julkaisu)):
            raise ValueError("Anna vähintään yksi hakuehto.")

        if vuosi:
            try:
                vuosi = int(vuosi)
            except ValueError as virhe:
                raise ValueError(
                    "Vuoden pitää olla kokonaisluku 1–9999."
                ) from virhe

            if not 1 <= vuosi <= 9999:
                raise ValueError(
                    "Vuoden pitää olla kokonaisluku 1–9999."
                )

        viitteet = self.varasto.listaa_teokset()
        tulokset = []

        for viite in viitteet:
            if tekija and tekija not in viite["tekijat"].casefold():
                continue

            if vuosi and viite["vuosi"] != vuosi:
                continue

            julkaisutiedot = " ".join((
                viite.get("kustantaja") or "",
                viite.get("journal") or "",
                viite.get("booktitle") or ""
            )).casefold()

            if julkaisu and julkaisu not in julkaisutiedot:
                continue

            tulokset.append(viite)

        return tulokset

    def lisaa_tagi(self, viiteavain, tagi):
        viiteavain = viiteavain.strip()
        tagi = self._tarkista_tagi(tagi)
        if not viiteavain:
            raise ValueError("Anna viiteavain.")
        return self.varasto.lisaa_tagi(viiteavain, tagi)

    def hae_tagilla(self, tagi):
        return self.varasto.hae_tagilla(self._tarkista_tagi(tagi))

    def listaa_tagit(self):
        return self.varasto.listaa_tagit()

    @staticmethod
    def _tarkista_tagi(tagi):
        tagi = tagi.strip().casefold()
        if not tagi:
            raise ValueError("Anna tagin nimi.")
        return tagi

    def hae_viite(self, viiteavain):
        return self.varasto.hae_viite(viiteavain)

    def paivita_viite(self, viite, alkuperainen_viiteavain):
        self.varasto.paivita_viite(
            viite,
            alkuperainen_viiteavain
        )

    def viiteavain_on_olemassa(self, viiteavain):
        return self.varasto.viiteavain_on_olemassa(viiteavain)

    def hae_viitteen_tagit(self, viiteavain):
        return self.varasto.hae_viitteen_tagit(
            viiteavain
        )


    def paivita_viitteen_tagit(
        self,
        viiteavain,
        tagit
    ):
        self.varasto.poista_viitteen_tagit(
            viiteavain
        )

        for tagi in tagit:
            self.lisaa_tagi(
                viiteavain,
                tagi
            )

    def aseta_kategoria(self, viiteavain, kategoria):
        viiteavain = viiteavain.strip()
        if not viiteavain:
            raise ValueError("Anna viiteavain.")
        self.varasto.aseta_kategoria(viiteavain, self._tarkista_kategoria(kategoria))

    def listaa_kategoriat(self):
        return self.varasto.listaa_kategoriat()

    def hae_kategorialla(self, kategoria):
        return self.varasto.hae_kategorialla(self._tarkista_kategoria(kategoria))

    @staticmethod
    def _tarkista_kategoria(kategoria):
        kategoria = kategoria.strip().casefold()
        if not kategoria:
            raise ValueError("Anna kategorian nimi.")
        return kategoria
