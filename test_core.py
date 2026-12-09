import itertools
import unittest

from core import audit, certificate, parse_answer, winner


class VotingTests(unittest.TestCase):
    def test_strict_parser(self):
        self.assertEqual(parse_answer("Working\nFINAL: -12\n"), -12)
        self.assertEqual(parse_answer("final: +03"), 3)
        self.assertEqual(parse_answer("FINAL: 0"), 0)
        for invalid in ["", "The answer is 12", "FINAL: 1.5", "FINAL: 1,000", "FINAL: 4 apples", "FINAL: 4\nMore text", "FINAL: 4 and 5", "FINAL: ", "FINAL: \\boxed{4}"]:
            self.assertIsNone(parse_answer(invalid), invalid)

    def test_ties_and_abstentions(self):
        self.assertIsNone(winner([None, None]))
        self.assertEqual(winner([3, None, 4, 3, 4]), 3)
        self.assertEqual(winner([-1, 1]), -1)
        self.assertFalse(certificate([None] * 5, 8)["certified"])
        self.assertFalse(certificate([3] * 4, 8)["certified"])
        self.assertTrue(certificate([3] * 5, 8)["certified"])

    def test_certificate_guarantees_all_possible_completions(self):
        # An unseen third candidate and abstentions are explicitly included.
        alphabet = [None, -1, 0, 1]
        for budget in range(1, 7):
            for full in itertools.product(alphabet, repeat=budget):
                full = list(full)
                for n in range(1, budget + 1):
                    cert = certificate(full[:n], budget)
                    if cert["certified"]:
                        self.assertEqual(cert["winner"], winner(full))

    def test_audit_counts_prefix_work_without_changing_full_work(self):
        samples = [dict(answer=a, output_tokens=10, prompt_tokens=20, seconds=0.5)
                   for a in [2, 2, 2, 2, 2, 3, 3, 3]]
        result = audit(samples, 8)
        self.assertEqual(result["prefix_n"], 5)
        self.assertEqual(result["generations_avoided"], 3)
        self.assertEqual(result["full_output_tokens"], 80)
        self.assertEqual(result["prefix_output_tokens"], 50)
        self.assertTrue(result["matched"])
        self.assertEqual(result["full_answer"], 2)
        self.assertEqual(len(samples), 8)

    def test_budget_validation(self):
        with self.assertRaises(ValueError):
            certificate([1, 1], 1)
        with self.assertRaises(ValueError):
            audit([{"answer": 1}], 8)


if __name__ == "__main__":
    unittest.main()
