# Paradigm Kryptos CTF

Checked on 2 December 2026. All ten challenge pages returned HTTP 200 and
supplied a ciphertext without sign-in. In puzzle order (PK1 through PK10),
their lengths are 192, 350, 280, 224, 272, 315, 279, 153, 144 and 504
letters. Every challenge gives the solver more ciphertext than K4's 97
letters. [Puzzle index](https://www.paradigm.xyz/kryptos-ctf/puzzles)

The public leaderboard records a first solve for each challenge. PK8 was
first solved on 6 September, PK9 on 2 October at 22:29 UTC and PK10 on
2 October at 22:52 UTC. All ten first-solve slots are filled. The rules
describe free submissions for registered competitors during the event,
which ends once all ten challenges are solved or the sponsor closes it.
The site still displays a sign-in link. Whether it accepts a new practice
submission after the event remains unverified. [Leaderboard](https://www.paradigm.xyz/kryptos-ctf/leaderboard)
· [Rules](https://www.paradigm.xyz/kryptos-ctf/rules)

## An offline check

The public index lists ciphertexts and the leaderboard lists solvers.
A participant separately published constructions for PK1 through PK7.
For PK1, subtract the repeating published key `PROVENANCE` from the
ciphertext, indexing both in `KRYPTOSABCDEFGHIJLMNQUVWXZ` from zero
and reducing modulo 26. Applying this rule to the official PK1 ciphertext
yields 192 letters beginning `INVESTIGATIONLOG`. The SHA-256 digest of
that uppercase ASCII plaintext, without spaces or a trailing newline, is
`c52a2399f1f4f3f526f583c4fd533b596fb345b28dfcb8865bf24f383b760a1a`.
This locally computed digest gives a reproducible fixture for a keyed
alphabet implementation. It measures reproduction with a disclosed key.
Recovery of an unknown key would require a separate experiment with the
key withheld. [PK1 ciphertext](https://www.paradigm.xyz/kryptos-ctf/pk1)
· [Participant's reconstruction](https://asynchronous.win/post/solving-pk1-pk7-at-paradigms-ctf/)

The original K4 has its own submission process. Paradigm describes a
one-dollar full-answer check against the plaintext Sanborn supplied.
This audit used public pages and performed the PK1 calculation locally.
[Project announcement](https://www.paradigm.xyz/2026/06/kryptos)
