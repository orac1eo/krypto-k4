# Reading the entrance copper plates

The CIA identifies International Morse on copper set between granite slabs at
the entrance to the New Headquarters Building. Jim Gillogly photographed the
openings on 27 October 1999. The [offline transcription](../data/morse.json)
records 14 stretches of single rows from his photographs. Each dot denotes a
round hole and each dash an elongated slot. The photographer's copyright
applies to the images, which are linked at their original resolution.
[CIA description](https://www.cia.gov/legacy/headquarters/kryptos-sculpture/) ·
[Gillogly's photographs](https://voynich.net/Kryptos/) ·
[Dunin's collection and photograph date](https://www.elonka.com/kryptos/)

## Marks and gaps

The fixture records 220 marks in 97 groups. Neighboring openings separated by
a visibly larger interval start a new group. Isolated dots stay in the data.
A larger gap can separate words or isolated dots. The records retain group
boundaries without assigning durations or word spaces. The direction refers
to the original photograph. It was chosen to make the familiar wording
readable. Reading the other way reverses both the list of groups and the
marks within each group.

Each fragment stops at a row end, plate seam or doubtful passage. Two
different rows can share the same filename. The names in the table identify
the marks, with E denoting an isolated dot. Text under rock, the lengths of
covered intervals, the order in which to visit the rows and a connection to
K4 remain unknown.

| Fragments | What the photographs show |
| --- | --- |
| `sos-exposed` | Two complete dots before three dashes and three more dots. The rock overlaps the expected position of a third leading dot. All eight clear marks form a single close-spaced run. Reading SOS as a distress signal would add the partly covered mark. [Photograph](https://voynich.net/Kryptos/full/morse-sos.jpg) |
| `rq` | Two groups of three and four marks. The gap following the first group is visibly greater than the gaps within either group. The final dash is next to the plate edge. The reverse direction reads YR. [Photograph](https://voynich.net/Kryptos/full/morse9.jpg) |
| `lucid`, `memory` | The lower row gives LUCID and three spaced dots. The upper row gives MEMORY and one spaced dot. Both run right to left in this view. The first dot of L lies near the stone. [Photograph](https://voynich.net/Kryptos/full/morse6.jpg) |
| `shadow`, `forces` | Two isolated dots precede and two follow SHADOW. Five follow FORCES. The four detail photographs overlap on the same two rows. [Whole plate](https://voynich.net/Kryptos/full/morse5.jpg) · [Five dots at the outer edge](https://voynich.net/Kryptos/full/morse1.jpg) · [Rock end](https://voynich.net/Kryptos/full/morse4.jpg) |
| `is-your`, `position-tail` | The outer row gives IS YOUR, preceded by a dash at the rock. U is two dots and a dash. On the inner row the rock interrupts the usual reading of POSITION. The fixture takes the contiguous ITION after the obstruction and stops at N. [Photograph](https://voynich.net/Kryptos/full/morse11.jpg) |
| `digetal`, `interpretat` | The upper row gives DIGETAL and three spaced dots. A partly visible hole precedes D. The unusually wide interval after the fourth letter contains no visible extra dot. The lower row is clear through INTERPRETAT. A further pair of dots and a dash reach the plate edge. Published readings divide these last marks differently. [Photograph](https://voynich.net/Kryptos/full/digetal.jpg) |
| `virtua`, `lly`, `invi`, `ible` | These two rows cross a seam. In the VIRTUALLY row two isolated dots precede V and one follows Y. The seam falls between A and L. In the INVISIBLE row a group with two dots on one plate and one on the other would give S if joined. The two fragments stop on either side of that group. [Outer section](https://voynich.net/Kryptos/full/morse12.jpg) · [Seam](https://voynich.net/Kryptos/full/morse10.jpg) · [Inner section](https://voynich.net/Kryptos/full/morse8.jpg) |

One apparent count can be checked without knowing Morse. On the upper row
of `morse12.jpg` the six isolated dots have approximate horizontal centers
at 1069, 948, 830, 711, 594 and 477 pixels from the left, before the close
pair at 363 and 323. Tyler Akins's published transcription lists five
isolated dots there. We used the six visible in Gillogly's 1280-pixel
photograph. Wilson's earlier transcription pairs dots and dashes with their
intended letters, but the surviving text mirror drops leading marks on
several lines. Akins also describes covered and truncated letters. These
are readings of the photographic material, which limits their independence.
[Original pixels](https://voynich.net/Kryptos/full/morse12.jpg) ·
[Akins's transcription](https://rumkin.com/reference/kryptos/k0/) ·
[Wilson's text as preserved by Dunin](https://www.elonka.com/kryptos/mirrors/daw/MorseCode.txt)

## Fixture conventions

`photo_base` plus the filename in `photo_sha256` resolves each source image.
The digest is SHA-256 of the original JPEG bytes. `groups` gives the retained
marks in reading order. `edge_observations` identifies uncertain or clipped
endpoints and the omitted seam marks. For example, keeping the dash before
IS YOUR as a separate group raises the total to 98 groups. The numerical
coincidence between the 97 retained groups and the length of K4 thus depends
on an editorial boundary. Treating a fragment as circular or joining two
fragments requires a further cipher assumption.
