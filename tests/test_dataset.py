"""Checks on the published files: coverage, consistency between formats, and a
real import of the SQLite scripts. Run after a build; CI runs them on every push."""

import csv
import json
import re
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import export_db                                   # noqa: E402
from export import CODE_WIDTH, PUBLIC_COLUMNS      # noqa: E402
from version import DATASET_VERSION                # noqa: E402


def read_csv():
    with open(ROOT / "csv" / "ward_mapping_2025.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class CoverageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_csv()
        cls.current = [r for r in cls.rows if r["is_pre_2025"] == "false"]

    def test_every_old_ward_and_island_district_is_present(self):
        self.assertEqual(len({r["old_ward_code"] for r in self.current if r["old_ward_code"]}), 10035)
        self.assertEqual(sorted(r["old_district_name"] for r in self.rows if not r["old_ward_code"]),
                         ["Bạch Long Vĩ", "Côn Đảo", "Cồn Cỏ", "Hoàng Sa", "Lý Sơn"])
        self.assertEqual(len({r["old_province_code"] for r in self.current}), 63)

    def test_every_new_ward_is_present(self):
        self.assertEqual(len({r["new_ward_code"] for r in self.rows}), 3321)
        self.assertEqual(len({r["new_province_code"] for r in self.rows}), 34)

    def test_no_duplicate_rows(self):
        self.assertEqual(len({tuple(r.values()) for r in self.rows}), len(self.rows))

    def test_codes_keep_leading_zeros(self):
        for r in self.rows:
            for c, width in CODE_WIDTH.items():
                self.assertTrue(r[c] == "" or (len(r[c]) == width and r[c].isdigit()), (c, r))

    def test_flag_is_true_or_false(self):
        self.assertEqual({r["is_pre_2025"] for r in self.rows}, {"true", "false"})


class FormatsAgreeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_csv()

    def test_json_matches_csv(self):
        with open(ROOT / "json" / "ward_mapping_2025.json", encoding="utf-8") as f:
            data = json.load(f)
        as_csv = [{c: "" if v is None else str(v).lower() if isinstance(v, bool) else v
                   for c, v in r.items()} for r in data]
        self.assertEqual(as_csv, self.rows)

    def test_compat_csv_has_the_same_rows(self):
        with open(ROOT / "csv" / "ward_mapping_2025_compat.csv", encoding="utf-8-sig", newline="") as f:
            self.assertEqual(sum(1 for _ in csv.DictReader(f)), len(self.rows))

    def test_every_sql_import_has_every_row(self):
        pattern = re.compile(r"^\(\d+, ", re.M)
        oracle = re.compile(rf"^INSERT INTO {export_db.TABLE} \(", re.M)
        for d in export_db.DIALECTS:
            path = ROOT / d.folder / f"{d.prefix}_ImportData_{export_db.TABLE}.sql"
            text = path.read_text(encoding="utf-8-sig")
            found = len(oracle.findall(text)) if d.batch == 1 else len(pattern.findall(text))
            self.assertEqual(found, len(self.rows), path.name)
            self.assertIn(DATASET_VERSION, text, path.name)


class SqliteImportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = sqlite3.connect(":memory:")
        for kind in ("CreateTables", "ImportData"):
            path = ROOT / "sqlite" / f"sqlite_{kind}_{export_db.TABLE}.sql"
            cls.db.executescript(path.read_text(encoding="utf-8"))

    def query(self, sql, *args):
        return self.db.execute(sql, args).fetchall()

    def test_row_count_and_version(self):
        self.assertEqual(self.query("SELECT COUNT(*) FROM ward_mapping_2025"), [(len(read_csv()),)])
        self.assertEqual(self.query("SELECT dataset_version FROM ward_mapping_2025_metadata"), [(DATASET_VERSION,)])

    def test_name_merged_before_the_reform_resolves(self):
        # Phường 9, Quận 8 joined Hưng Phú on 1 Jan 2025, which joined Chánh Hưng on 1 Jul 2025
        got = self.query("""SELECT DISTINCT new_ward_type, new_ward_name, new_province_name FROM ward_mapping_2025
                            WHERE old_province_name = 'Hồ Chí Minh' AND old_district_type = 'Quận'
                              AND old_district_name = '8' AND old_ward_name = '9'""")
        self.assertEqual(got, [("Phường", "Chánh Hưng", "Hồ Chí Minh")])

    def test_split_ward_has_one_row_per_new_ward(self):
        got = self.query("SELECT new_ward_name FROM ward_mapping_2025 WHERE old_ward_code = '00019' ORDER BY new_ward_code")
        self.assertEqual([n for (n,) in got], ["Ba Đình", "Hoàn Kiếm", "Ô Chợ Dừa", "Văn Miếu - Quốc Tử Giám"])

    def test_names_with_apostrophes_survive(self):
        self.assertEqual(self.query("SELECT new_ward_name FROM ward_mapping_2025 WHERE old_ward_name = 'Ea H''leo'"),
                         [("Ea H'Leo",)])

    def test_columns_match_the_csv(self):
        cols = [c for _, c, *_ in self.query("PRAGMA table_info(ward_mapping_2025)")]
        self.assertEqual(cols, ["id"] + PUBLIC_COLUMNS)


if __name__ == "__main__":
    unittest.main()
