import unittest
from server import make_code, trust_info, safe_cell

class KohlaTests(unittest.TestCase):
    def test_code_format(self):
        code = make_code("High Wycombe", {})
        self.assertRegex(code, r"^HIG-\d{4}$")

    def test_code_never_repeats_existing(self):
        existing = {f"HIG-{n}": {} for n in range(1000, 9999)}
        code = make_code("High", existing)
        self.assertNotIn(code, existing)

    def test_trust_labels(self):
        place = {"code": "HIG-1111", "confirmations": 0}
        self.assertEqual(trust_info(place, {})["trust_label"], "New")
        place["confirmations"] = 3
        self.assertEqual(trust_info(place, {})["trust_label"], "Verified")
        place["confirmations"] = 10
        self.assertEqual(trust_info(place, {})["trust_label"], "Trusted")

    def test_delivery_counts_double(self):
        place = {"code": "HIG-1111", "confirmations": 1}
        deliveries = {
            "KD-1": {"place_code": "HIG-1111", "status": "delivered"},
            "KD-2": {"place_code": "HIG-1111", "status": "created"},
        }
        info = trust_info(place, deliveries)
        self.assertEqual(info["trust_score"], 3)
        self.assertEqual(info["trust_label"], "Verified")

    def test_csv_cells_are_safe(self):
        self.assertEqual(safe_cell("=1+1"), "'=1+1")
        self.assertEqual(safe_cell("Food"), "Food")

if __name__ == "__main__":
    unittest.main()