import unittest

from src.learnpy_judge import evaluate


class EvaluatorTests(unittest.TestCase):
    def test_valid_submission_passes(self):
        source = """
def summarize(values):
    total = 0
    for value in values:
        if value > 0:
            total += value
    return total
"""
        rubric = {
            "required_functions": {"summarize": ["values"]},
            "requires": ["for_loop", "if"],
            "forbidden_calls": ["eval"],
            "forbidden_imports": ["os"],
        }

        result = evaluate(source, rubric)

        self.assertTrue(result.passed)
        self.assertEqual(result.score, 100)

    def test_missing_required_function_fails(self):
        result = evaluate(
            "for x in range(3):\n    print(x)\n",
            {"required_functions": {"solve": []}},
        )
        self.assertFalse(result.passed)

    def test_wrong_parameters_fail(self):
        result = evaluate(
            "def solve(a, b):\n    return a + b\n",
            {"required_functions": {"solve": ["values"]}},
        )
        self.assertFalse(result.passed)

    def test_forbidden_call_is_detected(self):
        result = evaluate(
            "value = eval('1 + 1')\n",
            {"forbidden_calls": ["eval"]},
        )
        check = next(
            item for item in result.checks
            if item.name == "forbidden call: eval"
        )
        self.assertFalse(check.ok)

    def test_forbidden_import_is_detected(self):
        result = evaluate(
            "import os\nprint(os.getcwd())\n",
            {"forbidden_imports": ["os"]},
        )
        self.assertFalse(result.passed)

    def test_unknown_requirement_fails_closed(self):
        result = evaluate(
            "x = 1\n",
            {"requires": ["magic_feature"]},
        )
        self.assertFalse(result.passed)

    def test_syntax_error_stops_other_checks(self):
        result = evaluate(
            "def bad(:\n pass",
            {"requires": ["for_loop"]},
        )
        self.assertEqual(len(result.checks), 1)
        self.assertFalse(result.passed)


if __name__ == "__main__":
    unittest.main()
