import unittest

from report import csv_report, tsv_report

ROWS = [{"name": "a", "n": 1}, {"name": "b, c"}]


class ReportTest(unittest.TestCase):
    def test_csv(self):
        self.assertEqual(csv_report(ROWS, ["name", "n"]), 'name,n\na,1\n"b, c",')

    def test_tsv(self):
        self.assertEqual(tsv_report(ROWS, ["name", "n"]), "name\tn\na\t1\nb, c\t")


if __name__ == "__main__":
    unittest.main()
