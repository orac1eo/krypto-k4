# Public constructions for PK8, PK9 and PK10

Checked on 7 December 2026. The three official challenge pages returned
HTTP 200 and supplied 153, 144 and 504 ciphertext letters, respectively.
We compared those letters with the public construction headers in
TTFH/KRYPTOS at commit `496976ebe008f9a5eaef8c52bb8ad06c3a4917f5`, dated
3 October 2026. Each matches exactly. A local implementation reproduces
both encryption and decryption for all three puzzles. The fixture records
the official-page hashes, source-header hashes, texts and layer parameters.
[Official PK8](https://www.paradigm.xyz/kryptos-ctf/pk8)
· [Official PK9](https://www.paradigm.xyz/kryptos-ctf/pk9)
· [Official PK10](https://www.paradigm.xyz/kryptos-ctf/pk10)
· [Pinned fixture](../data/ctf-late-solutions.json)

## The reproduced mechanisms

| Puzzle | Letters | Encryption construction | Exact ciphertext match |
| --- | ---: | --- | ---: |
| PK8 | 153 | Four Quagmire III layers using METE, METER, METIER, MASTERY | 153/153 |
| PK9 | 144 | Quagmire III with CLEPSYDRA, a 12-column spiral, then columnar transposition with BEAMWORK | 144/144 |
| PK10 | 504 | The preceding nine constructions concatenated into 21 elementary layers | 504/504 |

All substitutions use the KRYPTOS keyed alphabet. PK8's key lengths are
4, 5, 6 and 7. The four shifts add at each position, so the layers commute
and their combined shift is a sum of four periodic arrays. The reference
also verifies its own forward and inverse calculations.
[PK8 construction](https://github.com/TTFH/KRYPTOS/blob/496976ebe008f9a5eaef8c52bb8ad06c3a4917f5/src/ctf/PK8.h)

PK9 fills a complete rectangle by rows and reads a spiral beginning at the
top-right corner, moving down, left, up and right. The final columnar stage
orders columns alphabetically by BEAMWORK. The exact route direction and
composition order matter. Our spiral implementation peels rectangular
boundaries, independently of the reference's direction-and-visited-cell
implementation. [PK9 construction](https://github.com/TTFH/KRYPTOS/blob/496976ebe008f9a5eaef8c52bb8ad06c3a4917f5/src/ctf/PK9.h)
· [Reference transpositions](https://github.com/TTFH/KRYPTOS/blob/496976ebe008f9a5eaef8c52bb8ad06c3a4917f5/src/transposition.cpp)

PK10 includes the PK4 plaintext as a repeating running key, a 3×3 Hill
matrix obtained from ALCHEMIST in keyed-alphabet ranks, the four PK8
substitutions and the PK9 spiral/columnar stages. Its 504-letter length
supports the complete columnar widths 7, 8 and 9. The PK4 running-key text
also matches the earlier repository reconstruction digest. The local Hill
inverse uses the existing prime-field solver modulo 2 and 13, followed by
CRT recombination. [PK10 construction and full layer order](https://github.com/TTFH/KRYPTOS/blob/496976ebe008f9a5eaef8c52bb8ad06c3a4917f5/src/ctf/PK10.h)
· [Reference Hill operation](https://github.com/TTFH/KRYPTOS/blob/496976ebe008f9a5eaef8c52bb8ad06c3a4917f5/src/hill_cipher.cpp)

The locally computed SHA-256 digests of uppercase plaintext, with no spaces
or trailing newline, are

| Puzzle | SHA-256 |
| --- | --- |
| PK8 | `4c144cd2bd54b4cfac0c493d21a3a52d635844017070e19662b5f9ab9c447e7c` |
| PK9 | `c8e1b8907795acf780cbab42ec23191051dfb2fdccbfb1adbe875fe8dc03f1d8` |
| PK10 | `a2db145f258ec21fbeab7afb4031e624d3184b93a3eb834d54026ba9b792e1d9` |

These calculations use published keys and plaintexts. They establish exact
reproduction against the official inscriptions. Cryptanalytic recovery
with the keys withheld requires a separate experiment. The public
ahardkore verifier was a discovery aid and also attributes the recipes to
the pinned TTFH implementation. Our checked-in runner implements the
operations locally and uses the official ciphertexts as its comparison.
[Public verifier](https://github.com/ahardkore/Buttcrack---Cipher-Breaker/blob/main/kryptos/verify_pk10_solution.py)

## Consequences for the K4 search

The first concrete transfer is the PK8 shift structure

```
K[i] = U[i mod 4] + V[i mod 5] + W[i mod 6] + X[i mod 7]  (mod 26).
```

Start with four free periodic arrays in the fixed KRYPTOS alphabet, then
compare the ordinary alphabet and the previously used sign conventions.
Each known letter supplies a linear equation. Solve the first fragment
and measure which second-fragment letters its affine solution space can
predict. Report ranks and contradictions separately modulo 2 and 13.
Shared divisors between the periods create parameter dependencies, so the
22 raw key slots overstate the independent degrees of freedom. This is a
falsifiable source-derived construction even when the particular CTF
keywords are withheld.

The carry-clock tests used an affine position term and one or two floor
terms with constant coefficients. Free periodic arrays give a different
shift family. The previous exclusions for those carry clocks therefore
leave this periodic-key construction to be tested directly. The existing
single-period recurrence and aligned Hill results also retain their
stated scopes when operations are composed with intervening routes.

PK9 supplies a second concrete mechanism, a spiral followed by a keyed
columnar route. Its source defines complete rectangles. With K4's prime
length 97, transferring a nontrivial rectangular spiral requires an
explicit padding, deletion or ragged-cell rule. Such a rule would be a
new hypothesis to specify and test. PK10 supplies a complete layered
benchmark for checking whether a solver can recover a composition whose
intermediate texts have weak direct English scores.

Paradigm's announcement describes ten newly created Kryptos-style
challenges and separately describes its K4 plaintext verifier. The
reproduced CTF algorithms provide experimental mechanisms; a connection
to Sanborn's K4 construction still requires evidence.
[Paradigm announcement](https://www.paradigm.xyz/2026/06/kryptos)

## Primary Sanborn material and access observations

The primary Sanborn letter inspected in this audit is dated 12 November
2025. Its first page identifies Berlin's World Clock and refers to Egypt,
the Berlin Wall and message delivery. Its second page describes K5 as
97 characters long, with a similar coding system and BERLINCLOCK in the
same position as K4. A future public K5 ciphertext could support
related-message constraints, with key reuse treated as an additional
hypothesis. These statements add context without specifying a cipher
algorithm. [Original two-page letter](https://s3.documentcloud.org/documents/26229389/adobe-scan-nov-12-2025.pdf)

The letter PDF was retrieved and its two embedded page images were
inspected. The public DocumentCloud text endpoint and Elonka's August
letter page returned HTTP 403. The web reader could not open the official
challenge pages, while direct public HTTP retrieval succeeded. The first
PK10 request timed out and a retry succeeded. Paradigm's checked
announcement still describes K5 as a future release, and the guessed
`/kryptos/k5` path returned HTTP 404. This audit retrieved no K5 ciphertext
and verified no newer primary disclosure of K4's encryption mechanism.

Run `python3 experiments/ctf_late_solutions.py` to reproduce all three
local checks. The tests include the complete source fixtures and explicit
spiral direction and one-row/one-column cases.
[Local verifier](../experiments/ctf_late_solutions.py)
· [Tests](../experiments/test_ctf_late_solutions.py)
