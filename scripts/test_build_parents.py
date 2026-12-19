"""Unit tests for build_parents.py. Run with `make test`."""

import importlib.util
import json
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("build_parents", pathlib.Path(__file__).with_name("build_parents.py"))
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)


def item(name, note, address, ids):
    return [None, [None, None, f"{name}, {address}", None, address, [None, None, 38.8583927, -77.3553074], ids, "/g/x"], name, note]


def response(items):
    lst = [["id", 1], 4, [], [], "Parents dinner", "", None, None, items]
    return ")]}'\n" + json.dumps([lst])


class Parse(unittest.TestCase):
    def test_reads_name_note_town_and_street(self):
        out = bp.parse(response([item("Ozzie's", "Steak", "11880 Grand Commons Ave, Fairfax, VA 22030", ["1", "2"])]))
        self.assertEqual(out["title"], "Parents dinner")
        p = out["places"][0]
        self.assertEqual((p["name"], p["note"], p["street"], p["town"]), ("Ozzie's", "Steak", "11880 Grand Commons Ave", "Fairfax"))
        self.assertEqual((p["lat"], p["lng"]), (38.858393, -77.355307))

    def test_negative_place_id_becomes_unsigned_cid(self):
        out = bp.parse(response([item("A", None, "1 Main St, Vienna, VA 22180", ["1", "-9036174351638363577"])]))
        self.assertEqual(out["places"][0]["url"], "https://www.google.com/maps?cid=9410569722071188039")
        self.assertEqual(out["places"][0]["note"], "")

    def test_empty_list_is_an_error_so_the_committed_file_is_kept(self):
        with self.assertRaises(ValueError):
            bp.parse(response([]))


if __name__ == "__main__":
    unittest.main()
