"""Compare two passing tests against the original bug. Run with Python 3."""
import unittest


def original(query, items):
    return [item for item in items if query in item]


def corrected(query, items):
    if query == "":
        return []
    return original(query, items)


class SearchChecks(unittest.TestCase):
    def test_partial_match(self):
        self.assertEqual(self.search("tea", ["tea", "teapot", "cup"]), ["tea", "teapot"])

    def test_cleared_input(self):
        self.assertEqual(self.search("", ["tea", "cup"]), [])


def compare():
    for search in (original, corrected):
        for name in ("test_partial_match", "test_cleared_input"):
            check = SearchChecks(name)
            check.search = search
            result = check.run()
            print(search.__name__, name, "PASS" if result.wasSuccessful() else "FAIL")
            if result.errors:
                raise RuntimeError(result.errors[0][1])
            expected_failure = search is original and name == "test_cleared_input"
            if bool(result.failures) != expected_failure:
                raise SystemExit("Unexpected result. Inspect the implementation and test inputs.")


if __name__ == "__main__":
    compare()
