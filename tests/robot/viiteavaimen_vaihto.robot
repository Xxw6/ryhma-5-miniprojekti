*** Settings ***
Resource  resource.robot

*** Test Cases ***
Viiteavaimen Vaihto Onnistuu
    Lisaa Kirja  ${EMPTY}  Tervo, Jari  Ukko  2022  Otava
    Vaihda Viiteavain  Tervo2022  TervoUkko
    Syota  4
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  Viiteavain vaihdettu: Tervo2022 -> TervoUkko.
    Tulosteessa Pitaisi Olla  [TervoUkko] Tervo, Jari: Ukko (2022). Otava

Varattu Viiteavain Antaa Virheen
    Lisaa Kirja  ${EMPTY}  Tervo, Jari  Ukko  2022  Otava
    Lisaa Kirja  ${EMPTY}  Linna, Väinö  Tuntematon sotilas  1954  WSOY
    Vaihda Viiteavain  Tervo2022  Linna1954
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  Viiteavain Linna1954 on jo käytössä.

Olemattoman Viitteen Avaimen Vaihto Antaa Virheen
    Vaihda Viiteavain  EiOle2000  Uusi2000
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  Viiteavainta EiOle2000 ei löytynyt.

Virheellinen Uusi Viiteavain Antaa Virheen
    Lisaa Kirja  ${EMPTY}  Tervo, Jari  Ukko  2022  Otava
    Vaihda Viiteavain  Tervo2022  Tervo 2022
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla  Viiteavain ei saa sisältää välilyöntejä tai erikoismerkkejä.