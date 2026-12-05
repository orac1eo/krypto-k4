# A skipped key phase on a 97-letter worksheet

We combined the [K2 missing-cell hypothesis](material-clue.md) with the [K3 route transfer](route-transfer.md). The two turns permute 97 letters. A separate skip advances the key clock by one without moving any ciphertext letter. The clock runs on the plaintext when shifting before the turns and on the ciphertext when shifting afterward.

The search covered the identity and the two width orders 42→14 and 14→42, closing up empty cells after each turn. Both encryption orders were tested for each nonidentity route. For each of these five settings we tried periods 1–26, an unrestricted repeating numerical key, ordinary and KRYPTOS alphabets independently on each side, and both Vigenère and Beaufort. We placed the optional skip at each of the 96 internal boundaries. A skip at either outer boundary adds nothing because the key origin is free. The resulting 100,880 labelled settings can include equivalent crib constraints.

## The single compatible setting

All periods through 25 failed. At period 26, Beaufort with KRYPTOS on both sides fits if the shift precedes the 14→42 turns and the key skips a phase immediately before plaintext position 74. The 24 crib letters determine 23 distinct phases. The only repeated phase links plaintext `A` at position 23 to ciphertext `J` at position 52, and plaintext `K` at position 74 to ciphertext `W` at position 59. Both pairs require shift 23 modulo 26 in the keyed alphabet. All positions here are one-based.

The other three phases can take any shifts, leaving 17,576 complete keys. Every completion gives the following 85 fixed letters, including 61 outside the cribs. Each `?` marks a letter that depends on a free phase.

```
ZLHHSBWC???YPNOJLCMJOEASTNORTHEAST???JEUCWKZZLDBYCPACFUIYJSV???BERLINCLOCKSYXYRYSYBNI???DVBKJAGFQ
```

Exhaustive trigram scoring over all completions put `UST`, `SOG`, `IVI` and `ETO` in the four gaps. The highest-scoring reading re-encrypts exactly, as the construction predicts. Long fixed passages such as `JEUCWKZZLDBYCPACFUIYJSV` remain unexplained.

In 199 shuffles preserving the K4 letter inventory and crib placements, 175 admitted at least one compatible setting by period 26. Three first fitted at period 25, 172 first fitted at 26, and 24 had no fit. The observed first-fit period is common under this control. It gives little reason to favor this construction as K4's encryption method.

## Reproduction

```
python3 experiments/worksheet_composition.py --shuffles 199
python3 -m unittest discover -s experiments -p test_worksheet_composition.py
```

The shuffle seed is 1102601. Trigram scores exclude windows consisting entirely of public crib letters.
