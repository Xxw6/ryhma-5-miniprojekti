*** Settings ***
Resource    resource.robot

*** Test Cases ***
Kategorialla Listaus Palauttaa Vain Oikeat Viitteet
    Lisaa Kirja    eka    Tekija    Teos    2022    Otava
    Lisaa Kirja    toka    Muu    Toinen    2023    Otava
    Aseta Kategoria    eka    Kandi
    Syota    13
    Syota    KANDI
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [eka] Tekija: Teos (2022).
    Tulosteessa Ei Pitaisi Olla    [toka] Muu: Toinen (2023).

Viitteella On Vain Yksi Kategoria
    Lisaa Kirja    eka    Tekija    Teos    2022    Otava
    Aseta Kategoria    eka    kandi
    Aseta Kategoria    eka    gradu
    Syota    13
    Syota    kandi
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Ei viitteitä tässä kategoriassa.
    Syota    13
    Syota    gradu
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [eka] Tekija: Teos (2022).

Kategoriat Voi Listata
    Lisaa Kirja    eka    Tekija    Teos    2022    Otava
    Aseta Kategoria    eka    kandi
    Syota    14
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    kandi

Viite Voi Olla Ilman Kategoriaa
    Lisaa Kirja    eka    Tekija    Teos    2022    Otava
    Syota    4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [eka] Tekija: Teos (2022). Otava

Olematonta Viitetta Ei Voi Luokitella
    Aseta Kategoria    puuttuu    kandi
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Viiteavainta puuttuu ei löytynyt.

*** Keywords ***
Aseta Kategoria
    [Arguments]    ${avain}    ${nimi}
    Syota    12
    Syota    ${avain}
    Syota    ${nimi}
