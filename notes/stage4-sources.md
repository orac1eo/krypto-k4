# What the repeated EAST can test

Positions 22–25 and 31–34 of the plaintext both read EAST. The two
ciphertext groups are FLRV and GKSS. With aligned substitution and
zero-based A–Z indices, the second occurrence minus the first gives
1, 25, 1, 23 modulo 26. In either shift convention K = C − P or
K = C + P, the plaintext term cancels separately in each pair.
[Data and transcription](sources.md)

One contradiction survives any change of alphabet. At plaintext S,
the change in ciphertext is R to S. At plaintext T it is V to S.
A single invertible transformation taking the earlier cipher letters
to the later ones cannot send both R and V to S. In particular no
permutation of the alphabet makes the four changes a common additive
increment across nine places. Position-dependent changes remain possible.

The four differences are odd in the ordinary alphabet. Colin Patrick's
larger observation uses all repeated letters in both cribs: ciphertext
index plus position has consistent parity for each repeated plaintext
letter. The shared four-letter pattern contributed to the discovery.
The second crib cannot serve as fresh evidence for that published parity
rule. [Patrick's analysis, conventions and search history](https://www.kryptosbot.com/crib-parity)

## Which running-key hypothesis has a specified mechanism?

In the American Cryptogram Association's Gromark example, five decimal
digits form the primer. Four and five positions back supply each next
digit by addition modulo 10. Each digit shifts the ordinary plaintext
index into a mixed ciphertext alphabet. Its published example includes
a primer and a check digit outside the letters of the cryptogram. K4
supplies only the letters to our test.
[ACA construction and worked example](https://cryptogram.org/downloads/aca.info/ciphers/Gromark.pdf)

Rondeau's experiment 0069 reports zero exact fits across all base-ten
two-tap rules with maximum lag six, four forms and one unrestricted
alphabet. This includes the ordinary Gromark rule. Experiments 0011
and 0012 also cover progressive keys and plaintext autokey under their
listed conventions. A split-crib replication can tell us whether the
contradiction appears in the training fragment or upon transfer to the
other fragment. Both fragments were already public.
[Free-alphabet experiment](https://alexisrondeau.me/k4/exp/0069-gromark-with-a-free-alphabet/) ·
[Progressive keys](https://alexisrondeau.me/k4/exp/0011-progressive-key-period-sweep/) ·
[Plaintext autokey](https://alexisrondeau.me/k4/exp/0012-plaintext-autokey-chained-from-cribs/)

Bean's HistoCrypt 2021 study lets the plaintext and ciphertext alphabets
vary separately. For the five-digit decimal rule, his crib constraints
leave 39 primers out of 99,999 nonzero starts. We reproduced the 39 outputs
of his published C implementation. This model freedom matters: the primer
alone determines a stream of digits, while each decryption also requires
two ordered alphabets.
[Bean, §3](https://richardbean.id.au/papers/03_Bean_HistoCrypt2021.pdf) ·
[Bean's code and stated scope](https://github.com/RichardBean/k4testing)

## How many readings can one primer admit?

The following witness uses primer 10319, with the symbols of each alphabet
listed from rank 0 to rank 25. It satisfies the direct two-alphabet model
at all 24 known positions. The 13 distinct letters in the cribs fix only
their own entries in the plaintext alphabet. Of the 13 remaining letters,
12 appear somewhere in this witness's decryption. Permuting their 13
labels therefore produces 13! = 6,227,020,800 distinct 97-letter readings:
different assignments must change at least one of the 12 that occur.
Every reading retains all the cribs, the same primer and the same cipher
alphabet. The count concerns algebraic compatibility; English imposes
further constraints.

Run this example from the repository root with Python 3:

```python
import json
from pathlib import Path

record = json.loads(Path("data/k4.json").read_text())
p = "ESLKTRDBFAHGCJMPQIUVWNXYZO"
c = "GAQBSFYCZKRVPDNMELHIJOUWTX"
digits = [1, 0, 3, 1, 9]
for i in range(len(record["ciphertext"]) - 5):
    digits.append((digits[i] + digits[i + 1]) % 10)
reading = "".join(p[(c.index(ch) - d) % 26]
                  for ch, d in zip(record["ciphertext"], digits))
known = set()
for crib in record["cribs"]:
    i = crib["start"] - 1
    assert reading[i:i + len(crib["text"])] == crib["text"]
    known.update(crib["text"])
assert len(set(p) - known) == 13 and len(set(reading) - known) == 12
```

The two-alphabet model nevertheless makes predictions about pairs of
unknown letters. If two ciphertext letters agree, subtraction from their
shared rank gives equal plaintext letters exactly when their running
digits agree. At positions 47 and 48 the copper has ZZ. Each of the 39
surviving primers gives unequal digits there, so a candidate with a
plaintext double letter at 47–48 contradicts this entire model. Of 106
pairs outside the two cribs with equal ciphertext letters, 18 are forced
unequal by this test. The other 88 admit both relations across the primers.
[Primer and domain enumeration](../experiments/gromark.py)
