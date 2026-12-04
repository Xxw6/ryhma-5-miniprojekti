# Retrospektiivi: sprintti 2

Pidetty sprintin 2 päätteeksi

## Mikä toimi

- PR-käytäntö ja katselmoinnit toimivat.
- CI pysäytti virheet ennen mergeä.
- Valtaosa sprintin storyista valmistui (US6, US7, US9, US10, US13).

## Mikä ei toiminut

- **Työ kasautui sprintin loppuun.** US8 jäi kesken ja siirtyi sprinttiin 3. Sprinttiin otettiin 125 % kapasiteetista.
- **Hyväksytyt PR:t jäivät odottamaan mergeä.** Sillä välin main eteni, ja tekijälle tuli lisätyötä konfliktien vuoksi.
- **Merge-konflikteja korjattiin vasta lopussa**, mikä teetti ylimääräistä työtä.
- **Backlog ja burndown eivät olleet ajan tasalla.** Tyhjät solut näyttivät burndownissa väärin nollaa.
- **Automaattiset testit eivät löytäneet kaikkea.** Vanhan paikallisen tietokannan rakenne ei päivittynyt (`no such column: booktitle`), vaikka testit menivät läpi.

## Kehitystoimenpiteet sprinttiin 3

1. **Päivittäinen tilannekatsaus.** Jokainen käy vähintään kerran päivässä Teamsissa ja repossa, katselmoi odottavat PR:t ja päivittää omat backlog-rivinsä päivän päätteeksi.
   *Mittari:* burndownissa ei ole tyhjiä soluja, ja PR saa katselmoinnin vuorokauden sisällä.
2. **Hyväksytty PR mergetään heti.** Tekijä mergeää PR:n samana päivänä, kun se on hyväksytty ja CI on vihreä. Jos main on edennyt, tekijä hakee muutokset haaraansa (`git pull origin main`) ja korjaa konfliktit heti.
3. **Työ tasaisesti koko sprintille.** Pienempiä PR:iä useammin kuin yksi iso lopussa. Sprinttiin 3 otettiin 85 % kapasiteetista, jotta aikaa jää myös viimeistelyyn.
4. **Käytännön kokeilu ennen PR:ää.** Testien lisäksi tekijä ajaa sovelluksen käsin, myös olemassa olevalla `references.db`:llä, ja mainitsee PR-kuvauksessa, mitä kokeili.
