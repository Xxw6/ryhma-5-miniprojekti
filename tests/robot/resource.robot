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


Lisaa Artikkeli
    [Arguments]  ${viiteavain}  ${tekijat}  ${otsikko}  ${journal}  ${vuosi}  ${volume}  ${pages}
    Syota  2
    Syota  ${viiteavain}
    Syota  ${tekijat}
    Syota  ${otsikko}
    Syota  ${journal}
    Syota  ${vuosi}
    Syota  ${volume}
    Syota  ${pages}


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

Tallenna Bibtex
    [Arguments]    ${tiedostonimi}
    Syota    5
    Syota    ${tiedostonimi}

Poista Viite
    [Arguments]  ${viiteavain}
    Syota  6
    Syota  ${viiteavain}

Lisaa Tagi
    [Arguments]  ${viiteavain}  ${tagi}
    Syota  8
    Syota  ${viiteavain}
    Syota  ${tagi}

Vaihda Viiteavain
    [Arguments]  ${vanha}  ${uusi}
    Syota  15
    Syota  ${vanha}
    Syota  ${uusi}

Muokkaa Viitetta
    [Arguments]    ${viiteavain}    @{kentat}

    Syota    11
    Syota    ${viiteavain}

    FOR    ${kentta}    IN    @{kentat}
        Syota    ${kentta}
    END
