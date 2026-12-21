import unittest

from kvparse import parse_config


class HiddenParse(unittest.TestCase):
    def test_valid(self):
        text = "# comment\n\nname=web_1\nurl=http://x/?a=b\nempty=\n"
        self.assertEqual(
            parse_config(text),
            {"name": "web_1", "url": "http://x/?a=b", "empty": ""},
        )

    def test_empty_input(self):
        self.assertEqual(parse_config(""), {})

    def test_rejects(self):
        bad = [
            "a = 1",
            "a =1",
            "a= 1",
            "a=1 ",
            "A=1",
            "1a=1",
            "a-b=1",
            "noequals",
            "=1",
            " a=1",
        ]
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as cm:
                    parse_config(text)
                self.assertTrue(
                    str(cm.exception).startswith("line 1:"), str(cm.exception)
                )

    def test_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse_config("# c\na=1\n\nb=2\na=3\n")
        self.assertTrue(str(cm.exception).startswith("line 5:"), str(cm.exception))


if __name__ == "__main__":
    unittest.main()
