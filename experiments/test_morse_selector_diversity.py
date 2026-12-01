import unittest
from importlib.util import find_spec
from itertools import product

from morse_k3_recovery import slots_and_anchors
from morse_pulses import signal
from morse_selector_diversity import (
    count_schedules, inventory_total, minimum_forced, minimum_inventory, transition_table,
)
from morse_selectors import LETTERS, STATES, MorseText
from periods import DEFAULT_INPUT, read_cribs


def literal_windows(groups, length):
    windows = set()
    for letters in product(groups, repeat=4):
        for gaps in product((3, 7), repeat=3):
            source = signal(letters, gaps) + '_______'
            windows.update(source[i:i + length] for i in range(len(source) - length + 1))
    return windows


class SelectorDiversityTests(unittest.TestCase):
    def test_union_and_minima_against_literal_words(self):
        groups = ('.', '.-')
        reversed_groups = tuple(g[::-1] for g in groups)
        sets = [literal_windows(alphabet, 9) for alphabet in (groups, reversed_groups)]
        self.assertTrue(sets[0] & sets[1])
        self.assertNotEqual(*sets)
        ciphertext = 'AXCXAXBAB'
        planted = '_.___._--'
        anchors = {i: STATES.index(planted[i]) for i in (0, 2, 6)}
        choices = [([anchors[i]] if i in anchors else range(3)) for i in range(9)]
        accepted = {w for w in set.union(*sets) if all(w[i] == STATES[s] for i, s in anchors.items())}
        self.assertIn(planted, accepted)
        dfa = transition_table([MorseText(alphabet) for alphabet in (groups, reversed_groups)])
        self.assertEqual(count_schedules(dfa, choices), len(accepted))
        self.assertEqual(inventory_total(dfa, ciphertext, choices, len(accepted)),
                         sum(len(set(zip(w, ciphertext))) for w in accepted))

        def forced(tape):
            known_pairs = {(tape[i], ciphertext[i]) for i in anchors}
            return sum((state, c) in known_pairs for i, (state, c) in enumerate(zip(tape, ciphertext))
                       if i not in anchors)

        self.assertEqual(minimum_forced(dfa, ciphertext, choices, anchors),
                         min(forced(w) for w in accepted))

    @unittest.skipUnless(find_spec('pysat'), 'optional python-sat solver')
    def test_interval_solver_against_exhaustive_minimum(self):
        groups = ('.', '.-')
        ciphertext = 'ABCCABACD'
        windows = literal_windows(groups, len(ciphertext))
        for first, last in product(STATES, repeat=2):
            domains = [{first}] + [set(STATES)] * (len(ciphertext) - 2) + [{last}]
            accepted = [w for w in windows if w[0] == first and w[-1] == last]
            witness = minimum_inventory(ciphertext, domains, groups, (3, 7), 'g4')
            if accepted:
                self.assertIn(witness, accepted)
                self.assertEqual(len(set(zip(witness, ciphertext))),
                                 min(len(set(zip(w, ciphertext))) for w in accepted))
            else:
                self.assertIsNone(witness)

    def test_minimum_k4_witness(self):
        ciphertext, cribs = read_cribs(DEFAULT_INPUT)
        tape = ('_______.___.___._.___._---_.___._._._._______._______._______._'
                '---_._---___._._______._______.___')
        self.assertIsNotNone(MorseText([g[::-1] for g in LETTERS]).domains(tape))
        slots, _ = slots_and_anchors(ciphertext, tape, cribs)
        self.assertEqual(len(set(slots)), 40)
