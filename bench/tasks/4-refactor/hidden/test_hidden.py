import ast
import pathlib
import unittest

from report import csv_report, tsv_report

ROWS = [
    {"name": 'say "hi"', "n": 0, "note": None},
    {"name": "tab\there", "n": 2.5, "note": "line1\nline2"},
    {},
    {"name": "", "n": False, "extra": "ignored"},
]
COLS = ["name", "n", "note"]


class HiddenReport(unittest.TestCase):
    def test_csv(self):
        self.assertEqual(
            csv_report(ROWS, COLS),
            'name,n,note\n"say ""hi""",0,\ntab\there,2.5,"line1\nline2"\n,,\n,False,',
        )

    def test_tsv(self):
        self.assertEqual(
            tsv_report(ROWS, COLS),
            'name\tn\tnote\nsay "hi"\t0\t\ntab here\t2.5\tline1 line2\n\t\t\n\tFalse\t',
        )

    def test_header_escaping(self):
        self.assertEqual(csv_report([], ["a,b", "c"]), '"a,b",c')
        self.assertEqual(tsv_report([], ["a\tb", "c"]), "a b\tc")

    def test_empty(self):
        self.assertEqual(csv_report([], []), "")
        self.assertEqual(tsv_report([], []), "")

    def test_duplication_reduced(self):
        src = pathlib.Path(__file__).with_name("report.py").read_text()
        tree = ast.parse(src)
        loops = sum(isinstance(n, (ast.For, ast.comprehension)) for n in ast.walk(tree))
        # The original has 6 loops (3 per function); a shared helper needs about 3.
        self.assertLess(loops, 6, "loops are still duplicated per format")
        funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
        self.assertGreaterEqual(len(funcs), 2)


if __name__ == "__main__":
    unittest.main()
