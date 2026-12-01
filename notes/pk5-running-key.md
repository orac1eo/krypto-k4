# Using the preceding passage as a running key

In the Paradigm CTF, PK5 uses the full plaintext of PK4 as the key to a
shift cipher. Before the shifts, PK5's plaintext passes through an
eight-column transposition. This gives us a solved example of a plausible
reading of a sequence of panels: a previous passage supplies key material
for the next. The CTF and the sculpture have different authors.
[Participant's account](https://asynchronous.win/post/solving-pk1-pk7-at-paradigms-ctf/)

## Recovery control

We reconstructed the 224-letter PK4 key from its published ciphertext
using the reported column key UNDERLAY and shift keys OCHRE and VERDIGRIS.
The reference PK5 decryption also uses the reported column key TWOYEARS.
The fixture records the official ciphertexts and locally calculated
SHA-256 digests of these reconstructions. The digests check that the
reference calculation stays reproducible.
[Official PK4](https://www.paradigm.xyz/kryptos-ctf/pk4) ·
[Official PK5](https://www.paradigm.xyz/kryptos-ctf/pk5) ·
[Offline fixture](../data/pk4-pk5.json)

The search receives the PK4 text, the width, the alphabet, the layer
order and 13 plaintext letters at PK5 positions 22–34. It must find the
source starting offset, the column order and the direction of each column.
Across all 224 starting offsets, 8! orders and 2^8 column directions,
these observations give exactly one distinct 272-letter reading. The
remaining 259 letters all agree with the reference. Positions 64–74 were
checked after the search. Knowledge of how PK5 was constructed determined
the choice of attack.

## Transfer to the sculpture

For K4 the immediately preceding passage supplies three distinct 336-letter
sources: the K3 plaintext, the intermediate worksheet (its opening is
`ILNTAYES`) and the ciphertext on the copper. We read each cyclically
forwards and backwards from all 336 starting positions.
[K3 worksheet identification](k3-sources.md)

Write the 97 plaintext cells in rows of width 1–14, skip unfilled cells in
the final row, and read the columns in any order. Each column can read up
or down. The running key can shift before or after this route. In a single
shared alphabet, test C = P + K, C = P − K and C = K − P modulo 26. The
alphabet can be ordinary or KRYPTOS. Across all 1,008 settings, each with
336 offsets, **no route fits the 24 published letters**. This specifies
the route direction from row-written plaintext to column-read ciphertext.
Prior work also searched sculpture running keys combined with transposition.
[Earlier search record](https://github.com/jcolinpatrick/kryptos/blob/main/docs/exhaustion_audit_2026_04_08.md)

For a given set of emitted columns the next output position is determined
by the number of long and short columns already used. Each observation
within the next column fixes one running-key letter. Masks of allowed
starting offsets can be intersected across these observations and united
across routes reaching the same set of columns. This preserves existence
at each offset. On PK5 we enumerate all compatible paths to compare their
full decryptions. On synthetic ragged grids an independent enumeration
also checks individual routes and offsets in both layer orders.

Run `python3 experiments/column_running_key.py` from the repository root.
[Search and reconstruction](../experiments/column_running_key.py)
