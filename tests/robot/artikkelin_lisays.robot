*** Settings ***
Resource    resource.robot

*** Test Cases ***
Artikkelin Lisays Muodostaa Viiteavaimen Automaattisesti
    Lisaa Artikkeli    ${EMPTY}    Tervo, Jari    Testiartikkeli    Julkaisu X    2022    10    15-20
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Artikkeliviite tallennettu viiteavaimella Tervo2022.

Artikkelin Lisays Kayttaa Annettua Viiteavainta
    Lisaa Artikkeli    OmaAvain2022    Tervo, Jari    Testiartikkeli    Julkaisu X    2022    10    15-20
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Artikkeliviite tallennettu viiteavaimella OmaAvain2022.

Artikkeli Ilman Pakollista Kenttaa Antaa Virheen
    Lisaa Artikkeli    ${EMPTY}    Tervo, Jari    Testiartikkeli    ${EMPTY}    2022    10    15-20
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Täytä kaikki pakolliset kentät.

Artikkelin Vapaaehtoiset Kentat Voivat Olla Tyhjia
    Lisaa Artikkeli    ${EMPTY}    Tervo, Jari    Testiartikkeli    Julkaisu X    2022    ${EMPTY}    ${EMPTY}
    Syota    4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Tervo2022] Tervo, Jari: Testiartikkeli (2022). Julkaisu X

Lisatty Artikkeli Nakyy Listauksessa
    Lisaa Artikkeli    ${EMPTY}    Tervo, Jari    Testiartikkeli    Julkaisu X    2022    10    15-20
    Syota    4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Tervo2022] Tervo, Jari: Testiartikkeli (2022). Julkaisu X

Haku Loytaa Artikkelin Tekijan Perusteella
    Lisaa Artikkeli    ${EMPTY}    Tervo, Jari    Testiartikkeli    Julkaisu X    2022    10    15-20
    Syota    7
    Syota    Tervo
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Tervo2022] Tervo, Jari: Testiartikkeli (2022). Julkaisu X