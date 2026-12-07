import unittest
from string import ascii_uppercase

from independent_wheels import components_for
from origin_wheels import carry_patterns, symbolic_model
from periods import ALPHABETS
from two_carry_wheels import complete_alphabets, injective, model


class OriginWheelTests(unittest.TestCase):
    def test_full_vector_deduplication_and_unbounded_zero_tail(self):
        origin, length = 336, 97
        patterns = carry_patterns(origin, length)
        self.assertEqual(sorted(q for group, _ in patterns for q in group), list(range(1, origin+length+1)))
        self.assertEqual(len({vector for _, vector in patterns}), len(patterns))
        for group, vector in patterns:
            for period in group:
                self.assertEqual(vector, tuple((i+origin)//period-origin//period for i in range(length)))
        for period in (origin+length, origin+length+1, 1000000):
            self.assertEqual(tuple((i+origin)//period-origin//period for i in range(length)), (0,)*length)
        vector = tuple((i+origin)//400-origin//400 for i in range(length))
        self.assertNotEqual(vector, (0,)*length)
        self.assertTrue(any(400 in group and pattern == vector for group, pattern in patterns))

    def test_independent_origin_counter_plant_beyond_period_97(self):
        origin, q, r = 336, 400, 431
        a, b, d, constant = 5, 7, 9, 11
        plain, cipher = ALPHABETS['KRYPTOS'], ascii_uppercase[::-1]
        truth = ascii_uppercase * 4
        state, output = constant, []
        for i, letter in enumerate(truth):
            if i:
                state += a + (b if (origin+i) % q == 0 else 0) + (d if (origin+i) % r == 0 else 0)
            output.append(cipher[(plain.index(letter)+state) % 26])
        ciphertext = ''.join(output)
        graph = components_for(ciphertext, list(enumerate(truth, 1)))
        first = tuple((i+origin)//q-origin//q for i in range(len(truth)))
        second = tuple((i+origin)//r-origin//r for i in range(len(truth)))
        components, cycles = symbolic_model(graph, first, second)
        self.assertTrue(all(sum(x*y for x, y in zip(row, (a, b, d))) % 26 == 0 for row in cycles))
        self.assertTrue(injective(components, (a, b, d)))
        recovered = complete_alphabets(components, (a, b, d))
        self.assertIsNotNone(recovered)
        p, c = recovered
        reading = ''.join(p[(c.index(letter)-a*i-b*first[i]-d*second[i]) % 26]
                          for i, letter in enumerate(ciphertext))
        self.assertEqual(reading, truth)

    def test_zero_origin_symbolic_equations_match_existing_model(self):
        ciphertext = ascii_uppercase * 4
        graph = components_for(ciphertext, [(i, 'ABAC'[i % 4]) for i in range(1, 40)])
        first = tuple(i//3 for i in range(len(ciphertext)))
        second = tuple(i//7 for i in range(len(ciphertext)))
        self.assertEqual(symbolic_model(graph, first, second), model(graph, 3, 7))
