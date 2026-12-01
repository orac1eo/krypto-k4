# Sanborn's language under the K3 Morse schedule

The reversed K3 Morse window at offset 2,143 divides the 97 K4 positions
into 12 dot, 39 dash and 46 silent positions. If a separate alphabet
permutation enciphers each group, its plaintext must contain exactly 9,
22 and 21 distinct letters, respectively. We kept the placement, counts
and public cribs from Stage 9 fixed. None of 30,400 windows from Sanborn's
writing and transcribed speech reaches all three counts. [Origin of the
schedule and inventories](morse-k3-recovery.md)

## Texts and results

For each 97-letter window, replace positions 22–34 and 64–74 with the
two public K4 fragments. Count distinct letters in each state. Each row
reports the largest sum of the three counts and the smallest sum of the
absolute differences from the required vector. These extrema can occur
in different windows. The disjoint column counts 97-letter blocks starting
at the beginning of each passage and advancing by 97. The full scan
advances by one letter.

| Source | Passages | Letters | Windows | Disjoint | Largest sum | Smallest difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1990 K1, engraved reading | 1 | 63 | 0 | 0 | — | — |
| 1990 K2, corrected reading | 1 | 370 | 274 | 3 | 49 | 6 |
| 1991 ABC interview, spoken | 40 | 11,066 | 7,803 | 99 | 50 | 2 |
| 2010 American Physical Society abstract, written | 1 | 1,765 | 1,669 | 18 | 49 | 5 |
| 2012 Rhizome email interview, written | 3 | 2,914 | 2,626 | 28 | 51 | 1 |
| 2017 Atomic Heritage Foundation interview, spoken | 13 | 19,181 | 18,028 | 192 | 52 | 2 |
| 1990 K3, Carter adaptation, separate control | 1 | 336 | 240 | 3 | 49 | 5 |

The written sources contribute 4,569 windows. One window in the third
Rhizome passage, offset 1,476, reaches **8, 22, 21**. The spoken sources
contribute 25,831 windows. Only one reaches a sum of 52, at offset 7,363
in the first museum answer. Its vector is **11, 21, 20**. Both offsets
are zero-based in the normalized passage. K3 supplied the schedule and
is excluded from the 30,400-window total.

K1 and K2 are the closest comparisons in date and genre. K1 is too
short for this test. In K2 we used the corrected text confirmed in 2006,
retaining the X separators and the spelling on the panel. Sanborn
described the Carter passage separately when discussing authorship.
The interviews and the abstract sample different settings, and many
windows share 96 letters with a neighbor. The public fragments were
inserted synthetically. These frequencies measure the selected texts
under a fixed schedule. They give no probability for the author having
written K4. [K1 worksheet](k1-check.md) · [K2 correction](https://elonka.com/kryptos/CorrectedK2Announcement.html)
· [Sanborn's account of the passages](https://elonka.com/x/2005CNN.html)

## An exact check on the three Stage 5 books

Of the 1,343,117 overlapping book windows, the one at normalized offset
605,392 in Edgeworth has exactly the required counts. In that window,
plaintext positions 1 and 6 are I and B. The schedule assigns both
positions to silence and the ciphertext has O at both. One permutation
cannot decrypt O to both letters. Across the window, 135 unordered
same-state pairs violate the equality required in one direction or the
other. Together with the inventory screen this excludes every window
of the three books with the two cribs inserted under this placement.
[Corpus editions and preprocessing](language-data.md)

## Reproduction

Download the K2 correction page and the interview sources linked below.
Copy only the five paragraphs under “Abstract” from the APS page to a
UTF-8 text file. The reader strips the displayed TeX font commands and
keeps the titles. Optional source arguments can be run individually.
Running the script without them reproduces the K3 row.

```sh
python -m pip install pypdf==7.2.0
python experiments/morse_author_controls.py \
  --k2 k2.html --abc abc.pdf --aps aps.txt \
  --rhizome rhizome.pdf --museum museum.html --books gutenberg.zip
```

* The ABC B-roll interview was recorded in 1991 and transcribed by Elonka
  Dunin and Andy Zimolzak in 2004. Bold type marks Martin's questions and
  three emphasized words in Sanborn's answers. The reader keeps the latter
  and drops a background direction and the printed URL. [ABC transcript](https://www.thekryptosproject.com/media/transcripts/pdfs/1991a.pdf)
* Sanborn is the named author of the February 2010 abstract. The Rhizome
  PDF dates the published email to January 26, 2012. Its three extracted
  portions are on pages 2, 4–5 and 7–9. [APS meeting abstract](https://meetings-archive.aps.org/apr/2010/a5/1/)
  · [Rhizome interview on the artist's site](https://jimsanborn.net/Rhizome%20for%20print%202.pdf)
* The museum interview was recorded on February 3, 2017. Only Sanborn's
  turns enter the scan. Paragraphs within an answer stay together.
  Interviewer prompts and bracketed editorial insertions are omitted.
  [Museum interview and transcript](https://ahf.nuclearmuseum.org/voices/oral-histories/jim-sanborns-interview/)

The reader keeps letters A–Z and never forms a window across a passage
boundary. A SHA-256 digest of the normalized passages joined by a single
newline identifies both the words and their segmentation. The script
checks the five source digests and the book archive digest before reporting
results. [Experiment](../experiments/morse_author_controls.py) ·
[Boundary and permutation tests](../experiments/test_morse_author_controls.py)
