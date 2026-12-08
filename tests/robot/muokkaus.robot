*** Settings ***
Resource    resource.robot
Library  AppLibrary.py

*** Test Cases ***
Olemattoman Viitteen Muokkaus Antaa Virheilmoituksen
    Syota    11
    Syota    Testi1999
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viitettä 'Testi1999' ei löytynyt.

Kirjan Muokkaus Onnistuu
    Lisaa Kirja    Teppo2004    Teppo, Tuoppi    Ankka    2004    Otava

    Syota    11
    Syota    Teppo2004
    Syota    Teppo2005
    Syota    Teppo, Tuoppi
    Syota    Ankkala
    Syota    2005
    Syota    Tammi
    Syota   ${EMPTY}
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viite Teppo2005 päivitetty.

    Syota    4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Teppo2005] Teppo, Tuoppi: Ankkala (2005). Tammi


Viiteavaimen Vaihto Kaytossa Olevaan Estetaan
    Lisaa Kirja    Teppo2003    Teppo, Tuoppi    Ankkala    2003    Otava
    Lisaa Kirja    Matti2005    Matti, Mattila    Matola    2005    WSOY

    Syota    11
    Syota    Teppo2003
    Syota    Matti2005
    Syota    Teppo, Tuoppi
    Syota    Ankkala
    Syota    2003
    Syota    Otava
    Syota   ${EMPTY}
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viiteavain on jo käytössä.

Muokkauksessa Voi Jattaa Arvot Ennalleen
    Lisaa Kirja    Teppo2002    Teppo, Tuoppi    Ankkala    2002    Otava

    Syota    11
    Syota    Teppo2002
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viite Teppo2002 päivitetty.

Tagit Paivittyvat Muokkauksen Yhteydessa
    Lisaa Kirja    Terttu2001    Terttu, Turha    Tuosta    2001    Otava
    Lisaa Tagi    Terttu    vanha

    Syota    11
    Syota    Terttu2001
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    uusi, testi
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viite Terttu2001 päivitetty.

    Syota    9
    Syota    uusi
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    [Terttu2001] Terttu, Turha: Tuosta (2001).

Artikkeli Viitteen Muokkaus Onnistuu
    Lisaa Artikkeli
    ...    Terttu1980
    ...    Terttu, Turha
    ...    Tuosta Noin
    ...    Aku Ankka
    ...    1980
    ...    1
    ...    1-10

    Syota    11
    Syota    Terttu1980
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    Tuosta Noin
    Syota    Aku Ankka
    Syota    1980
    Syota    2
    Syota    11-20
    Syota   ${EMPTY}
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viite Terttu1980 päivitetty.


Konferenssiviitteen Muokkaus Onnistuu
    Lisaa Konferenssiviite
    ...    Aku1980
    ...    Aku, Ankka
    ...    Ankkalinna
    ...    Aku Ankka
    ...    1980
    ...    1
    ...    10-20
    ...    Sanoma

    Syota    11
    Syota    Aku1980
    Syota    ${EMPTY}
    Syota    ${EMPTY}
    Syota    Aku Ankka
    Syota    1980
    Syota    Oops
    Syota    2
    Syota    21-40
    Syota    Sanoma
    Syota    ${EMPTY}
    Kaynnista Sovellus

    Tulosteessa Pitaisi Olla    Viite Aku1980 päivitetty.
