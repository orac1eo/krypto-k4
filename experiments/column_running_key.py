"""Search a ragged columnar route and every start of a cyclic running key together."""

import json
from functools import lru_cache
from hashlib import sha256
from itertools import product

from column_order import grid_route
from k3 import column_route
from periods import ALPHABETS, DEFAULT_INPUT, read_cribs


class KeyOffsets:
    """Bit b is set when a source starting at b supplies the required shift."""

    def __init__(self, source, alphabet, message_length):
        size = len(source)
        self.all = (1 << size) - 1
        at_zero = [0] * 26
        for i, letter in enumerate(source):
            at_zero[alphabet.index(letter)] |= 1 << i
        self.at = []
        for i in range(message_length):
            k = i % size
            self.at.append([((bits >> k) | (bits << (size - k))) & self.all for bits in at_zero])


def search(ciphertext, cribs, width, alphabet, key, *, after, plain_sign, key_sign):
    """C = plain_sign*P + key_sign*K. Return fitting offsets and a route enumerator."""
    n = len(ciphertext)
    if not 1 <= width <= n:
        raise ValueError("Column width must be within the message")
    short, extra = divmod(n, width)
    longs = (1 << extra) - 1
    full = (1 << width) - 1
    cipher = [alphabet.index(ch) for ch in ciphertext]
    rows = [[] for _ in range(width)]
    for position, ch in cribs:
        row, column = divmod(position - 1, width)
        rows[column].append((row, position - 1, alphabet.index(ch)))

    @lru_cache(maxsize=None)
    def possible(column, start, upward):
        height = short + (column < extra)
        offsets = key.all
        for row, pos, plain in rows[column]:
            dest = start + (height - 1 - row if upward else row)
            required = key_sign * (cipher[dest] - plain_sign * plain) % 26
            offsets &= key.at[dest if after else pos][required]
            if not offsets:
                break
        return offsets

    def available(used):
        rest = full ^ used
        while rest:
            bit = rest & -rest
            yield bit, bit.bit_length() - 1
            rest ^= bit

    # Once the subset of emitted columns is fixed, the next ciphertext
    # position is fixed as well. Paths with that subset can share offsets.
    layer = {0: key.all}
    for depth in range(width):
        following = {}
        for used, offsets in layer.items():
            start = short * depth + bin(used & longs).count("1")
            for bit, col in available(used):
                candidates = offsets & (possible(col, start, False) | possible(col, start, True))
                if candidates:
                    mask = used | bit
                    following[mask] = following.get(mask, 0) | candidates
        layer = following
        if not layer:
            break

    def routes(offset):
        def visit(used, start):
            if used == full:
                yield ()
                return
            for bit, col in available(used):
                for upward in (False, True):
                    if possible(col, start, upward) & (1 << offset):
                        for suffix in visit(used | bit, start + short + (col < extra)):
                            yield ((col, upward),) + suffix
        return visit(0, 0)

    return layer.get(full, 0), routes


def decrypt(cipher, route, alphabet, source, offset, after, plain_sign=1, key_sign=1):
    letters = [""] * len(cipher)
    order = [col for col, _ in route]
    upward = {col for col, up in route if up}
    for dest, pos in enumerate(grid_route(len(cipher), order, upward)):
        k = alphabet.index(source[(offset + (dest if after else pos)) % len(source)])
        letters[pos] = alphabet[plain_sign * (alphabet.index(cipher[dest]) - key_sign * k) % 26]
    return "".join(letters)


def pk5_control():
    records = json.loads(DEFAULT_INPUT.with_name("pk4-pk5.json").read_text(encoding="ascii"))
    alphabet = ALPHABETS["KRYPTOS"]

    def route(word):
        return [(i, False) for i in sorted(range(len(word)), key=lambda i: (word[i], i))]

    def reference(passage, name):
        digest = sha256(passage.encode("ascii")).hexdigest()
        if digest != records[name]["reconstructed_plaintext_sha256"]:
            raise ValueError(f"{name} reconstruction differs from the stored digest")
        return passage

    intermediate = "".join(alphabet[(alphabet.index(c)
                                     - alphabet.index("OCHRE"[i % 5])
                                     - alphabet.index("VERDIGRIS"[i % 9])) % 26]
                           for i, c in enumerate(records["pk4"]["ciphertext"]))
    source = reference(decrypt(intermediate, route("UNDERLAY"), alphabet, "K", 0, True), "pk4")
    cipher = records["pk5"]["ciphertext"]
    truth = reference(decrypt(cipher, route("TWOYEARS"), alphabet, source, 0, True), "pk5")
    # Only the first 13 reference letters in the K4 clue layout enter the search.
    train = [(i, truth[i - 1]) for i in range(22, 35)]
    key = KeyOffsets(source, alphabet, len(cipher))
    offsets, routes = search(cipher, train, 8, alphabet, key, after=True, plain_sign=1, key_sign=1)
    candidates = {decrypt(cipher, r, alphabet, source, at, True)
                  for at in range(len(source)) if offsets & (1 << at) for r in routes(at)}
    checked = {p for p in candidates if p[63:74] == truth[63:74]}
    return len(candidates), len(checked), truth in checked


def scan_k4():
    text, cribs = read_cribs(DEFAULT_INPUT)
    k3 = json.loads(DEFAULT_INPUT.with_name("k3.json").read_text(encoding="ascii"))
    widths = range(1, 15)
    cases = fits = 0
    k3["worksheet"] = "".join(k3["plaintext"][i] for i in column_route(336, 42))
    for name, backwards, (label, alphabet) in product(
            ("plaintext", "worksheet", "ciphertext"), (False, True), ALPHABETS.items()):
        source = k3[name][::-1] if backwards else k3[name]
        key = KeyOffsets(source, alphabet, len(text))
        for width, after, (p, k) in product(widths, (False, True), ((1, 1), (1, -1), (-1, 1))):
            offsets, routes = search(text, cribs, width, alphabet, key, after=after,
                                      plain_sign=p, key_sign=k)
            cases += 1
            while offsets:
                bit = offsets & -offsets
                at = bit.bit_length() - 1
                route = next(routes(at))
                reading = decrypt(text, route, alphabet, source, at, after, p, k)
                assert all(reading[i - 1] == ch for i, ch in cribs)
                print(name, backwards, label, width, after, p, k, at, route, reading)
                fits += 1
                offsets ^= bit
    print("K3 source and route settings:", cases, "with 336 starting offsets each")
    print("Setting and offset pairs admitting a route:", fits)


if __name__ == "__main__":
    candidates, checked, recovered = pk5_control()
    print("PK5 readings fitting 13 letters:", candidates, "passing the second span:", checked,
          "full reference recovered:", recovered)
    scan_k4()
