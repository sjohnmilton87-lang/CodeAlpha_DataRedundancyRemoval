import unittest
from core import MemoryStore, process

A = {"name": "Asha Kumar", "email": "asha@example.com", "phone": "9876543210"}

class Tests(unittest.TestCase):
    def setUp(self):
        self.store = MemoryStore()
        process(A, self.store)

    def status(self, **changes):
        return process({**A, **changes}, self.store)["status"]

    def test_duplicate_with_different_formatting(self):
        self.assertEqual(self.status(email=" ASHA@example.com ", phone="+91 98765 43210"), "redundant")

    def test_invalid(self):
        self.assertEqual(self.status(email="wrong"), "invalid")

    def test_similar_name_needs_review_then_confirm(self):
        new = dict(email="a2@example.com", phone="9123456780")
        self.assertEqual(self.status(**new), "review")
        self.assertEqual(self.status(**new, confirm=True), "unique")

if __name__ == "__main__":
    unittest.main()
