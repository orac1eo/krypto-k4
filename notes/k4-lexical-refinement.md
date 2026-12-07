# Direct word-likelihood refinement of the saved K4 finalists

The complete native search saved twenty readings ranked by fourgrams and
twenty ranked by the stationary word model. Their union contains forty
distinct texts. Starting from each complete key, we applied the existing
deterministic lexical refinement procedure with at most twenty accepted
steps. Each step evaluates every legal swap of two unobserved letters in
one alphabet and chooses the largest strict word-likelihood improvement.
Schedules and observed alphabet placements stay fixed.

Every endpoint is checked independently by re-encrypting all 97 letters,
checking the public plaintext and recomputing its lexical score. The output
records the complete initial and final alphabets, selection rank, score
trajectory and each accepted move.

## Results

All forty starts reached a single-swap local optimum after between one and
sixteen improving steps. They produced forty different endpoint texts.
The procedure evaluated 46,980 labelled neighborhood entries, including
the current state at each step. Its separate per-parent
caches scored 45,957 distinct texts in total. The maximum improvement from
an individual parent was 30.055006 log-probability units.

The highest final lexical score was −273.256234, compared with −278.323397
for the best saved parent. The winning endpoint came from the parent ranked
fifteenth by lexical likelihood, whose initial score was −283.504445.
Its schedule is (q,r,a,b,d) = (12,68,1,22,20), and its reading is

```
OAOFSRMBWWXXCMWXJUSTLEASTNORTHEASTOWASSHEHXKURYIYZJRSXGRMXLDIDWBERLINCLOCKKAPMJWBAJMYVERYBYTURNSA
```

The text remains incoherent. Recognizable fragments were chosen by the
word-likelihood objective and do not independently validate the key. The
comparison concerns the same K4 ciphertext, clue constraints and scoring
model throughout. It provides no probability of having recovered K4.

A local optimum here applies only to one unused-letter swap in one
alphabet, under the fixed schedule and placement. Multiple simultaneous
swaps, different placements and other mechanisms remain outside the
bound. The selection of these forty starts also inherits the finite
fourgram search that generated them.

Run `python3 experiments/k4_lexical_refinement.py` to reproduce the endpoints.
[All keys and trajectories](../data/k4-lexical-refinement.json) ·
[Refinement driver](../experiments/k4_lexical_refinement.py)

A separate endpoint check recomputed all forty scores and ciphertexts and
rescored all 5,760 legal single swaps, plus the forty endpoint states. No
swap improved its endpoint's lexical likelihood.
