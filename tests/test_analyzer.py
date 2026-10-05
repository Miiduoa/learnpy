import unittest

from src.learnpy_judge import analyze


class AnalyzerTests(unittest.TestCase):
    def test_collects_structure(self):
        source = """
import math

def area(radius):
    if radius < 0:
        return 0
    return math.pi * radius * radius

for value in [1, 2, 3]:
    area(value)
"""
        facts = analyze(source)

        self.assertTrue(facts.syntax_ok)
        self.assertEqual(facts.functions[0].name, "area")
        self.assertEqual(facts.functions[0].parameters, ("radius",))
        self.assertEqual(facts.for_loops, 1)
        self.assertEqual(facts.if_statements, 1)
        self.assertIn("math", facts.imports)
        self.assertIn("math.pi", facts.calls or ())

    def test_reports_syntax_error(self):
        facts = analyze("def broken(:\n    pass")
        self.assertFalse(facts.syntax_ok)
        self.assertIn("line", facts.syntax_error)


if __name__ == "__main__":
    unittest.main()
