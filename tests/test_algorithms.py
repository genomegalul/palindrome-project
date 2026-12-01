"""Check both palindrome solvers against exhaustive short-string results."""

import itertools
import random
import unittest

from palindrome_bench import center_expansion, manacher


def oracle(text: str) -> str:
    """Find the leftmost longest palindrome by checking every substring."""
    best = ""
    best_start = 0
    for start in range(len(text)):
        for end in range(start + 1, len(text) + 1):
            part = text[start:end]
            if part == part[::-1] and (len(part) > len(best) or (len(part) == len(best) and start < best_start)):
                best, best_start = part, start
    return best


class TestPalindromes(unittest.TestCase):
    """Validate odd, even, repeated, Unicode, and random strings."""

    def test_known_examples(self) -> None:
        """Check representative edge cases and known answers."""
        examples = {
            "": "",
            "a": "a",
            "abba": "abba",
            "babad": "bab",
            "cbbd": "bb",
            "aaaa": "aaaa",
            "abc": "a",
            "aaabaaaa": "aaabaaa",
            "^#$$#^": "^#$$#^",
            "🙂a🙂": "🙂a🙂",
        }
        for text, expected in examples.items():
            with self.subTest(text=text):
                self.assertEqual(center_expansion(text), expected)
                self.assertEqual(manacher(text), expected)

    def test_exhaustive_small_strings(self) -> None:
        """Match an exhaustive oracle for all binary strings of length 0 to 9."""
        for n in range(10):
            for characters in itertools.product("ab", repeat=n):
                text = "".join(characters)
                expected = oracle(text)
                self.assertEqual(center_expansion(text), expected)
                self.assertEqual(manacher(text), expected)

    def test_random_strings(self) -> None:
        """Match the oracle for 200 seeded random strings."""
        rng = random.Random(19)
        for _ in range(200):
            text = "".join(rng.choices("abxy#🙂", k=rng.randrange(0, 45)))
            expected = oracle(text)
            self.assertEqual(center_expansion(text), expected)
            self.assertEqual(manacher(text), expected)
