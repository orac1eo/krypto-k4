"""Run one frequency-preserving diagnostic through the full two-carry filter."""

from random import Random
from time import perf_counter

from periods import DEFAULT_INPUT, read_cribs
from two_carry_wheels import scan


if __name__ == '__main__':
    ciphertext, cribs = read_cribs(DEFAULT_INPUT)
    shuffled = ''.join(Random(15013).sample(ciphertext, len(ciphertext)))
    started = perf_counter()
    counts, survivors = scan(shuffled, cribs)
    print('Seed:', 15013)
    print('Necessary-condition counts:', dict(counts))
    print('Period pairs with a survivor:', len({s[:2] for s in survivors}))
    print('Elapsed seconds:', perf_counter() - started)
    print('Alphabet packing was not tested. One shuffle does not estimate a null distribution.')
