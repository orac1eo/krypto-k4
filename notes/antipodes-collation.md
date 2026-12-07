# Photographic checks of the two Antipodes K4 copies

This source check compares directly readable photographic fragments with
the repository's K4 transcription. It introduces no cipher model and no
new plaintext claim. The two occurrences are copies of the ciphertext,
not two independently keyed messages.

The Smithsonian identifies *Antipodes* as a 1997 work by James Sanborn,
accession 98.22. Its collection page links the image asset
`HMSG-98.22-000001`. The retrieved 2,657 by 4,000 pixel image shows both
English K4 regions on the same panel. The date of the work does not date
the photograph. [Museum record](https://hirshhorn.si.edu/collection/artwork/?edanUrl=edanmdm%3Ahmsg_98.22)
· [Museum image](https://ids.si.edu/ids/deliveryService?id=HMSG-98.22-000001&max_w=6000)

Elonka Dunin's comparison page reports two K4 occurrences and different
spacing after them. It also warns that some gallery images may depict a
different version of the work. The closeups used here are assigned to the
upper or lower occurrence by their surrounding rows and their correspondence
with the museum overview. This is visual identification, not an independent
provenance record for each photograph. Individual photographers and capture
dates are not identified on the gallery pages. [Published comparison](https://www.elonka.com/kryptos/sanborn/old/antipodes.html)
· [Gallery page 1](https://www.elonka.com/kryptos/sanborn/antipodes/images1.html)
· [Gallery page 2](https://www.elonka.com/kryptos/sanborn/antipodes/images2.html)

## Recorded observations

Eleven explicit letter strings were read from the photographs. Each record
names its image and describes its location. No unreadable prefix or suffix
is supplied from the reference text. The initial reader knew the K4
transcription, so this is an unblinded visual check. A second reader independently inspected the cited photographic spans.
Neither review was blinded to the existing transcription.

That review found that two proposed lower-copy strings included prefixes
outside the cited image crop. It also identified an uncertain leading glyph
in a third string. These strings were shortened to the directly supported
spans before computing the final coverage. Reference agreement alone would
not have detected those attribution errors.

| Occurrence | Explicitly observed positions | Positions left unobserved | Exact reference alignments |
| --- | ---: | ---: | ---: |
| Upper K4 copy | 97 | 0 | Seven overlapping strings |
| Lower K4 copy | 43 | 54 | Four strings |
| Total | 140 | 54 | Eleven strings |

All eleven recorded strings have a unique exact location in the 97-letter
reference. The upper union covers the full text. The lower observation mask
is

```
OBKRUOX?????????????????VQQPRNGKSS????????????????????????WINFBNYPVTT?????????????CDIGKUHUAUEKCAR
```

Question marks are unobserved positions, not inferred letters and not
photographically established gaps in the sculpture. Aligning a substring
to the reference determines where the observation is compared; it does not
independently establish the contents or spacing of intervening unreadable
cells. This record does not claim a complete 194-cell collation.

Two boundary observations agree with the published comparison. In the upper
copy a visibly wider blank interval separates the ending `CAR` from the
following `EMU`. The corresponding lower boundary has approximately normal
letter spacing. The images do not supply a precise spacing measurement or
an instruction to insert or delete a ciphertext letter. No altered K4
transcription follows from this check.

## Reproduction and limits

The fixture records the seven used image URLs, byte counts and SHA-256
digests, the access date, the literal readings and their locators. The
museum image and the numbered gallery images were retrieved on 7 December
2026. A request for the generic `Antipodes.jpg` image timed out. Additional
gallery views were inspected but contributed no further lower-copy letters
to this conservative record. Photograph files remain local inspection
material and are not distributed with the repository.

The script aligns only the explicitly transcribed strings. A reading that
has zero or multiple exact reference locations remains unresolved; its
letters are not credited to a position. Tests verify that overlapping
readings leave all other cells unknown and that ambiguous or unmatched
readings cannot silently become a completed transcription.

```
python3 experiments/antipodes_collation.py
python3 experiments/antipodes_collation.py --images /path/to/downloaded/images
python3 -m unittest discover -s experiments -p test_antipodes_collation.py
```

For the optional byte verification, name each downloaded image using its
fixture asset ID followed by `.jpg`. Image hashes establish which bytes were
inspected, not whether a visual reading is correct.

This check supports the existing ciphertext transcription and the reported
boundary-spacing difference. A later copy could preserve an error from the
original; matching copies therefore do not prove that no worksheet or
engraving error occurred. The spacing difference also cannot decide between
cipher mechanisms. Better independently attributed photographs would be
needed to complete the remaining 54 lower-copy positions.

[Observation fixture](../data/antipodes-collation.json)
· [Alignment and byte checks](../experiments/antipodes_collation.py)
· [Tests](../experiments/test_antipodes_collation.py)
