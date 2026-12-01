# The Alexanderplatz World Clock in 1989

The clock had the same city plates from the 1985 reconstruction until the 1997 refit. This dates the lettering much more tightly than the 1969 opening date. One photograph within that interval establishes the relative positions of four city names. Sanborn's public letter identifies the World Clock and mentions the fall of the Wall. It supplies neither a viewing time nor a rule for reading the plates. [Burgaß, p. 33, note 10](https://bc.pollub.pl/Content/634/PDF/zabytki.pdf#page=33) · [Sanborn's letter](https://www.documentcloud.org/documents/26229389-adobe-scan-nov-12-2025/)

## Which parts moved

The metalworker Kunsch describes 24 aluminum plates in each of two city bands. The hour numerals 1 through 24 sit on a separate ring between the bands and make one revolution per day. The city bands stay fixed. Four conventional dials on the shaft below them show Berlin time. A Federal Archive photograph dated 11 August 1989 shows one of these dials. A photograph of an hour numeral under a city therefore records a time-dependent alignment. Adjacent city plates give a fixed sector difference. [Kunsch construction record](https://kunsch-metallbau.de/referenzen-/weltzeituhr-berlin-alexanderplatz/) · [Burgaß, p. 33](https://bc.pollub.pl/Content/634/PDF/zabytki.pdf#page=33) · [Bundesarchiv, Bild 183-1989-0811-023](https://www.bild.bundesarchiv.de/dba/en/search/?query=Bild+183-1989-0811-023)

Erhard Pansegrau photographed the American sectors facing the camera. The archive describes the photograph as undated, circa 1986–1990. The plate seams in the lower band give the following partial transcription. Sector numbers here are relative to the first plate, increasing to the viewer's right. The table records selected legible names on each plate. [Pansegrau, AKG668482, catalogue and photograph](https://www.akg-images.de/asset/668482/Berlin,-Weltzeituhr--Foto-um-1986)

| Relative sector | Visible lettering |
| ---: | --- |
| 0 | GUATEMALA above MANAGUA |
| +1 | PANAMA |
| +2 | CARACAS |

A 1987 television segment also uses Managua to demonstrate the Berlin clock. In the 1997 refit, restorers replaced 25 aluminum plates. A contemporary report lists 20 newly added city names, including Oslo, Jerusalem and Cape Town, and describes Kyiv's displayed difference from Berlin decreasing by one hour. A proposed literal key containing any of those three added cities cannot have been copied from the 1989 clock. A complete 1989 name string would require evidence for the remaining faces, their spellings and the traversal across the upper and lower bands. [1987 footage, rbb media](https://www.youtube.com/watch?v=VZku6UKrO5Y) · [Burgaß, p. 34](https://bc.pollub.pl/Content/634/PDF/zabytki.pdf#page=34) · [Berliner Zeitung, 12 December 1997](https://www.berliner-zeitung.de/article/20-staedtenamen-wurden-bei-der-restaurierung-ergaenzt-frisch-poliert-die-weltzeituhr-dreht-sich-bald-7079)

## A 24-sector transposition

The 24 sectors and the length of K4 suggest a short pencil-and-paper experiment. Write four consecutive turns of 24 letters around a cylinder, then place the 97th letter in any sector on a fifth turn. Allow every full turn its own starting sector and either direction. Read the cylinder one sector at a time, keeping the same vertical direction throughout. Test this permutation and its inverse, each composed with any one-to-one substitution on the alphabet. Sector numbering can start at zero because every turn and the spare cell already have free phases. A reversal of the sector traversal is likewise absorbed by reflecting every turn and the spare sector.

There are `2 × 24 × 48⁴ = 254,803,968` labelled schedules per encryption direction. The first factor chooses the vertical direction. For each schedule, the 24 known plaintext letters prescribe a partial substitution. A plaintext letter forced to two ciphertext letters, or two plaintext letters forced to one ciphertext letter, rules out the schedule. The implementation prunes a partial schedule as soon as either contradiction occurs. No language score or guess about the missing 73 letters enters the test. [Clue positions and transcription](sources.md) · [Search implementation](../experiments/clock_turns.py)

| Input | Forward schedules that fit | Inverse schedules that fit |
| --- | ---: | ---: |
| Synthetic ciphertext generated in the tested direction | 4 | 7 |
| K4 | 0 | 0 |

Run `python3 experiments/clock_turns.py` from the repository root. Each synthetic ciphertext uses the public letters at their original positions, a planted cylinder layout and a seeded alphabet permutation. Multiple surviving schedules illustrate how little uniqueness a control using 24 letters can guarantee. The K4 exclusion covers this sector-by-sector readout with a single alphabet permutation. City-name running keys, skips between sectors and position-dependent substitutions require different tests.
