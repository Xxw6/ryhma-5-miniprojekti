*** Settings ***
Resource    resource.robot

*** Test Cases ***
Bibtex Tallennus Ilmoittaa Tyhjasta Tietokannasta
    Tallenna Bibtex    ${EMPTY}
    Kaynnista Sovellus
    Tulosteessa Pitaisi Olla    Ei tallennettuja teoksia.

Bibtex Tallennus Onnistuu
    Lisaa Kirja    ${EMPTY}    Tervo, Jari    Ukko    2022    Otava
    Tallenna Bibtex    robot_testi.bib
    Kaynnista Sovellus
    Tulosteessa Pitaisi Sisaltaa    BibTeX tallennettu: