*** Settings ***
Resource  resource.robot

*** Test Cases ***
Konferenssiviitteen Lisays Muodostaa Viiteavaimen Automaattisesti
    Lisaa Konferenssiviite  ${EMPTY}  Tervo, Jari  Esimerkkiartikkeli  Proceedings of Example Conference  2022  10  15-20  Example Publisher
    Syota  4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  [Tervo2022] Tervo, Jari: Esimerkkiartikkeli (2022). Proceedings of Example Conference

Konferenssiviitteen Lisays Kayttaa Annettua Viiteavainta
    Lisaa Konferenssiviite  OmaAvain2022  Tervo, Jari  Esimerkkiartikkeli  Proceedings of Example Conference  2022  10  15-20  Example Publisher
    Syota  4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  [OmaAvain2022] Tervo, Jari: Esimerkkiartikkeli (2022). Proceedings of Example Conference

Konferenssiviite Ilman Pakollista Kenttaa Antaa Virheen
    Lisaa Konferenssiviite  ${EMPTY}  Tervo, Jari  Esimerkkiartikkeli  ${EMPTY}  2022  10  15-20  Example Publisher
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  Täytä kaikki pakolliset kentät.

Konferenssiviitteen Vapaaehtoiset Kentat Voivat Olla Tyhjia
    Lisaa Konferenssiviite  ${EMPTY}  Tervo, Jari  Esimerkkiartikkeli  Proceedings of Example Conference  2022  ${EMPTY}  ${EMPTY}  ${EMPTY}
    Syota  4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  [Tervo2022] Tervo, Jari: Esimerkkiartikkeli (2022). Proceedings of Example Conference
