# K1 substitution control

Sanborn's worksheet gives three letters per cell: plaintext, key and
ciphertext. Its second group of rows spells `ILLUSION` in the plaintext.
Under its first L the key row has C and the ciphertext row has K. That K
is position 57 of the 63 letters on the sculpture, counting from 1.
[Sanborn's worksheet, published in 2010](https://graphics8.nytimes.com/packages/pdf/national/20101121codeweb.pdf)
· [Paradigm's K1 grid](https://www.paradigm.xyz/kryptos/k1)

Index the alphabet `KRYPTOSABCDEFGHIJLMNQUVWXZ` from zero. Encryption
adds the plaintext and key indices modulo 26. With the ordinary spelling
`ILLUSION` and repeating key `PALIMPSEST`, 62 of 63 ciphertext letters
match. At position 57, L + S gives 17 + 6 = 23 (W). The observed L + C
gives 17 + 9 = 26, or 0 (K). Decoding K with the regular key S gives
index 20 (Q), accounting for the published reading `IQLUSION`.

Using C only at position 57 reproduces all 63 engraved letters.
Repeating `PALIMPCEST` throughout instead disagrees at positions 7, 17,
27, 37 and 47. The local discrepancy is visible on the worksheet. Its
cause and any analogous discrepancy in K4 remain open.

The following Python calculation compares the full transcription.

```python
alphabet = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
key = "PALIMPSEST"
cipher = "EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD"
plain = "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFILLUSION"
for i, (p, c) in enumerate(zip(plain, cipher)):
    k = key[i % len(key)]
    predicted = alphabet[(alphabet.index(p) + alphabet.index(k)) % 26]
    if predicted != c:
        print(i + 1, p, k, predicted, c)
```

The single output row is `57 L S W K`.
