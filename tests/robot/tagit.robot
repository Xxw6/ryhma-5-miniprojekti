*** Settings ***
Resource    resource.robot

*** Test Cases ***
Samalla Viitteella Voi Olla Useita Tageja
    Lisaa Kirja    Tervo2022    Tervo, Jari    Ukko    2022    Otava
    Syota    8
    Syota    Tervo2022
    Syota    kandi
    Syota    8
    Syota    Tervo2022
    Syota    kirjallisuus
    Kaynnista Sovellus

    Syota    9
    Syota    KANDI
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Tervo2022] Tervo, Jari: Ukko (2022).

    Syota    9
    Syota    kirjallisuus
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Tervo2022] Tervo, Jari: Ukko (2022).

Tagihaku Palauttaa Vain Oikeat Viitteet
    Lisaa Kirja    Martin2008    Martin, Robert    Clean Code    2008    Prentice Hall
    Lisaa Kirja    Tervo2022    Tervo, Jari    Ukko    2022    Otava
    Syota    8
    Syota    Martin2008
    Syota    ohjelmointi
    Kaynnista Sovellus

    Syota    9
    Syota    ohjelmointi
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Martin2008] Martin, Robert: Clean Code (2008).
    Tulosteessa Ei Pitaisi Olla    [Tervo2022] Tervo, Jari: Ukko (2022).

Tuntematon Tagi Antaa Tyhjan Tuloksen
    Syota    9
    Syota    tuntematon
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Ei hakutuloksia.

Tagien Listaus Nayttaa Viitteiden Maaran
    Lisaa Kirja    Martin2008    Martin, Robert    Clean Code    2008    Prentice Hall
    Lisaa Kirja    Tervo2022    Tervo, Jari    Ukko    2022    Otava
    Lisaa Tagi    Martin2008    kandi
    Lisaa Tagi    Tervo2022    kandi
    Lisaa Tagi    Tervo2022    gradu
    Syota    10
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    gradu: 1 viite
    Tulosteessa Pitaisi Olla    kandi: 2 viitettä

Tagien Listaus Ilman Tageja Antaa Ilmoituksen
    Syota    10
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Ei tageja.
