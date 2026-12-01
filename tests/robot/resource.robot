*** Settings ***
Library  AppLibrary.py

*** Keywords ***
Lisaa Kirja
    [Arguments]  ${viiteavain}  ${tekijat}  ${otsikko}  ${vuosi}  ${kustantaja}
    Syota  1
    Syota  ${viiteavain}
    Syota  ${tekijat}
    Syota  ${otsikko}
    Syota  ${vuosi}
    Syota  ${kustantaja}


Lisaa Konferenssiviite
    [Arguments]  ${viiteavain}  ${tekijat}  ${otsikko}  ${booktitle}  ${vuosi}  ${volume}  ${pages}  ${kustantaja}
    Syota  3
    Syota  ${viiteavain}
    Syota  ${tekijat}
    Syota  ${otsikko}
    Syota  ${booktitle}
    Syota  ${vuosi}
    Syota  ${volume}
    Syota  ${pages}
    Syota  ${kustantaja}


Poista Viite
    [Arguments]  ${viiteavain}
    Syota  6
    Syota  ${viiteavain}

Lisaa Tagi
    [Arguments]  ${viiteavain}  ${tagi}
    Syota  8
    Syota  ${viiteavain}
    Syota  ${tagi}
