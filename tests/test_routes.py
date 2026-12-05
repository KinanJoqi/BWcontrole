import io
import unittest

from routes import COLUMNS, convert


def run_csv(*rows):
    return convert(io.StringIO("\n".join([",".join(COLUMNS), *rows])))["features"]


class RouteTests(unittest.TestCase):
    def test_duplicates_keep_order_and_longitude_first(self):
        rows = run_csv("S5,S5,BW,#123abc,A|48|9;B|49|10",
                       "S5,S5,BE,#123abc,C|50|12;D|51|13", "S5,S5,BW,#123abc,B|49|10;A|48|9")
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["geometry"]["coordinates"][0], [9, 48])

    def test_reports_all_invalid_rows(self):
        with self.assertRaises(ValueError) as error:
            run_csv("X,X,ZZ,#123abc,A|48|9;B|49|10", "Y,Y,BW,#ffff00,A|NaN|9;B|49|10")
        self.assertIn("line 2", str(error.exception))
        self.assertIn("line 3: stop 1", str(error.exception))

    def test_quoted_names_and_loop(self):
        rows = run_csv('1,1,BW,#ffffff,"Stadt, West|48|9;Ost|49|10;Stadt, West|48|9"')
        self.assertEqual(rows[0]["properties"]["stops"][::2], ["Stadt, West"] * 2)

    def test_empty_short_and_malformed(self):
        for stops in ["A|48|9", "|48|9;B|49|10", "A|48|190;B|49|10", "A|48;B|49|10"]:
            with self.subTest(stops=stops), self.assertRaises(ValueError):
                run_csv("1,1,BW,#ffff00," + stops)
