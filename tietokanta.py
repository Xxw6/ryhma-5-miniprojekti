import sqlite3


class ViiteVarasto:
    def __init__(self, yhteys):
        self.yhteys = yhteys
        self.yhteys.row_factory = sqlite3.Row
        self.yhteys.execute("PRAGMA foreign_keys = ON")
        self.yhteys.execute("""
            CREATE TABLE IF NOT EXISTS "references" (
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
        self.yhteys.execute("""
            CREATE TABLE IF NOT EXISTS tagit (
                id INTEGER PRIMARY KEY,
                nimi TEXT NOT NULL UNIQUE
            )
        """)
        self.yhteys.execute("""
            CREATE TABLE IF NOT EXISTS viite_tagit (
                viite_id INTEGER NOT NULL,
                tagi_id INTEGER NOT NULL,
                PRIMARY KEY (viite_id, tagi_id),
                FOREIGN KEY (viite_id)
                    REFERENCES "references" (id) ON DELETE CASCADE,
                FOREIGN KEY (tagi_id)
                    REFERENCES tagit (id) ON DELETE CASCADE
            )
        """)
        self.yhteys.execute("""
            CREATE TABLE IF NOT EXISTS kategoriat (
                id INTEGER PRIMARY KEY,
                nimi TEXT NOT NULL UNIQUE
            )
        """)
        self.yhteys.execute("""
            CREATE TABLE IF NOT EXISTS viite_kategoriat (
                viite_id INTEGER PRIMARY KEY,
                kategoria_id INTEGER NOT NULL,
                FOREIGN KEY (viite_id)
                    REFERENCES "references" (id) ON DELETE CASCADE,
                FOREIGN KEY (kategoria_id)
                    REFERENCES kategoriat (id) ON DELETE CASCADE
            )
        """)
        self.yhteys.commit()

    def lisaa_teos(self, teos):
        try:
            with self.yhteys:
                self.yhteys.execute("""
                    INSERT INTO "references"
                        (citekey, entry_type, author, title, year, publisher)
                    VALUES (:viiteavain, 'book', :tekijat, :otsikko, :vuosi, :kustantaja)
                """, teos)
        except sqlite3.IntegrityError as virhe:
            raise ValueError("Viiteavain on jo käytössä.") from virhe

    def lisaa_artikkeli(self, artikkeli):
        try:
            with self.yhteys:
                self.yhteys.execute("""
                    INSERT INTO "references"
                        (citekey, entry_type, author, title, year,
                         journal, volume, pages)
                    VALUES (
                        :viiteavain, 'article', :tekijat, :otsikko,
                        :vuosi, :journal, :volume, :pages
                    )
                """, artikkeli)
        except sqlite3.IntegrityError as virhe:
            raise ValueError("Viiteavain on jo käytössä.") from virhe

    def lisaa_konferenssiviite(self, viite):
        try:
            with self.yhteys:
                self.yhteys.execute("""
                    INSERT INTO "references"
                        (citekey, entry_type, author, title, year,
                         booktitle, volume, pages, publisher)
                    VALUES (
                        :viiteavain, 'inproceedings', :tekijat, :otsikko,
                        :vuosi, :booktitle, :volume, :pages, :kustantaja
                    )
                """, viite)
        except sqlite3.IntegrityError as virhe:
            raise ValueError("Viiteavain on jo käytössä.") from virhe

    def poista_viite(self, viiteavain):
        with self.yhteys:
            kursori = self.yhteys.execute(
                'DELETE FROM "references" WHERE citekey = ?', (viiteavain,)
            )
        return kursori.rowcount > 0

    def lisaa_tagi(self, viiteavain, tagi):
        with self.yhteys:
            viite = self.yhteys.execute(
                'SELECT id FROM "references" WHERE citekey = ?', (viiteavain,)
            ).fetchone()
            if viite is None:
                raise ValueError(f"Viiteavainta {viiteavain} ei löytynyt.")

            self.yhteys.execute(
                "INSERT INTO tagit (nimi) VALUES (?) ON CONFLICT (nimi) DO NOTHING",
                (tagi,)
            )
            tagi_id = self.yhteys.execute(
                "SELECT id FROM tagit WHERE nimi = ?", (tagi,)
            ).fetchone()["id"]

            kursori = self.yhteys.execute("""
                INSERT INTO viite_tagit (viite_id, tagi_id) VALUES (?, ?)
                ON CONFLICT (viite_id, tagi_id) DO NOTHING
            """, (viite["id"], tagi_id))

        return kursori.rowcount > 0

    def listaa_teokset(self):
        rivit = self.yhteys.execute("""
            SELECT id, citekey AS viiteavain,
                   entry_type AS tyyppi,
                   author AS tekijat,
                   title AS otsikko,
                   year AS vuosi,
                   publisher AS kustantaja,
                   journal, booktitle, volume, pages
            FROM "references"
            ORDER BY id
        """).fetchall()

        return [dict(rivi) for rivi in rivit]



    def listaa_artikkelit(self):
        rivit = self.yhteys.execute("""
            SELECT id, citekey AS viiteavain,
                   author AS tekijat,
                   title AS otsikko,
                   year AS vuosi,
                   journal, volume, pages
            FROM "references"
            WHERE entry_type = 'article'
            ORDER BY id
        """).fetchall()

        return [dict(rivi) for rivi in rivit]

    def hae_tagilla(self, tagi):
        rivit = self.yhteys.execute("""
            SELECT v.id, v.citekey AS viiteavain, v.entry_type AS tyyppi,
                   v.author AS tekijat, v.title AS otsikko, v.year AS vuosi,
                   v.publisher AS kustantaja, v.journal, v.booktitle,
                   v.volume, v.pages
            FROM "references" AS v
            JOIN viite_tagit AS vt ON vt.viite_id = v.id
            JOIN tagit AS t ON t.id = vt.tagi_id
            WHERE t.nimi = ?
            ORDER BY v.id
        """, (tagi,)).fetchall()

        return [dict(rivi) for rivi in rivit]

    def listaa_tagit(self):
        rivit = self.yhteys.execute("""
            SELECT t.nimi, COUNT(vt.viite_id) AS maara
            FROM tagit AS t
            JOIN viite_tagit AS vt ON vt.tagi_id = t.id
            GROUP BY t.id
            ORDER BY t.nimi
        """).fetchall()

        return [dict(rivi) for rivi in rivit]

    def hae_viite(self, viite):
        kursori = self.yhteys.cursor()

        kursori.execute(
            'SELECT * FROM "references" WHERE citekey = ?',
            (viite,)
        )

        rivi = kursori.fetchone()

        return dict(rivi) if rivi else None

    def paivita_viite(self, viite, alkuperainen_viiteavain,):
        self.yhteys.execute(
            """
            UPDATE "references"
            SET
                citekey=?,
                author=?,
                title=?,
                year=?,
                publisher=?,
                journal=?,
                booktitle=?,
                volume=?,
                pages=?
            WHERE citekey=?
            """,
            (
                viite.get("citekey"),
                viite.get("author"),
                viite.get("title"),
                viite.get("year"),
                viite.get("publisher"),
                viite.get("journal"),
                viite.get("booktitle"),
                viite.get("volume"),
                viite.get("pages"),
                alkuperainen_viiteavain,
            ),
        )

        self.yhteys.commit()

    def viiteavain_on_olemassa(self, viiteavain):
        rivi = self.yhteys.execute(
            'SELECT 1 FROM "references" WHERE citekey = ?',
            (viiteavain,)
        ).fetchone()

        return rivi is not None

    def hae_viitteen_tagit(self, viiteavain):
        rivit = self.yhteys.execute("""
            SELECT t.nimi
            FROM tagit t
            JOIN viite_tagit vt ON vt.tagi_id = t.id
            JOIN "references" v ON v.id = vt.viite_id
            WHERE v.citekey = ?
            ORDER BY t.nimi
        """, (viiteavain,)).fetchall()

        return [rivi["nimi"] for rivi in rivit]


    def poista_viitteen_tagit(self, viiteavain):
        self.yhteys.execute("""
            DELETE FROM viite_tagit
            WHERE viite_id = (
                SELECT id
                FROM "references"
                WHERE citekey = ?
            )
        """, (viiteavain,))

        self.yhteys.commit()

    def aseta_kategoria(self, viiteavain, kategoria):
        with self.yhteys:
            viite = self.yhteys.execute(
                'SELECT id FROM "references" WHERE citekey = ?', (viiteavain,)
            ).fetchone()
            if viite is None:
                raise ValueError(f"Viiteavainta {viiteavain} ei löytynyt.")
            self.yhteys.execute(
                "INSERT INTO kategoriat (nimi) VALUES (?) ON CONFLICT (nimi) DO NOTHING",
                (kategoria,)
            )
            kategoria_id = self.yhteys.execute(
                "SELECT id FROM kategoriat WHERE nimi = ?", (kategoria,)
            ).fetchone()["id"]
            self.yhteys.execute("""
                INSERT INTO viite_kategoriat (viite_id, kategoria_id) VALUES (?, ?)
                ON CONFLICT (viite_id) DO UPDATE SET kategoria_id = excluded.kategoria_id
            """, (viite["id"], kategoria_id))

    def listaa_kategoriat(self):
        rivit = self.yhteys.execute(
            "SELECT nimi FROM kategoriat ORDER BY nimi"
        ).fetchall()
        return [rivi["nimi"] for rivi in rivit]

    def hae_kategorialla(self, kategoria):
        rivit = self.yhteys.execute("""
            SELECT v.id, v.citekey AS viiteavain, v.entry_type AS tyyppi,
                   v.author AS tekijat, v.title AS otsikko, v.year AS vuosi,
                   v.publisher AS kustantaja, v.journal, v.booktitle, v.volume, v.pages
            FROM "references" AS v
            JOIN viite_kategoriat AS vk ON vk.viite_id = v.id
            JOIN kategoriat AS k ON k.id = vk.kategoria_id
            WHERE k.nimi = ?
            ORDER BY v.id
        """, (kategoria,)).fetchall()
        return [dict(rivi) for rivi in rivit]
