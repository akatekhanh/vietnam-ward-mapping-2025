"""Unit tests for the database export: literals, batching, and a real import
of a few hand-made records into SQLite."""

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import export_db                                   # noqa: E402
from export import PUBLIC_COLUMNS                  # noqa: E402
from version import DATASET_VERSION                # noqa: E402

BY_FOLDER = {d.folder: d for d in export_db.DIALECTS}


def record(**over):
    r = {"old_ward_code": "27403", "old_ward_name": "9", "old_ward_type": "Phường",
         "old_district_code": "776", "old_district_name": "8", "old_district_type": "Quận",
         "old_province_code": "79", "old_province_name": "Hồ Chí Minh", "old_province_type": "Thành phố",
         "new_ward_code": "27418", "new_ward_name": "Chánh Hưng", "new_ward_type": "Phường",
         "new_province_code": "79", "new_province_name": "Hồ Chí Minh", "new_province_type": "Thành phố",
         "is_pre_2025": True}
    r.update(over)
    assert list(r) == PUBLIC_COLUMNS
    return r


class LiteralTest(unittest.TestCase):
    def test_apostrophe_is_doubled(self):
        self.assertEqual(export_db.sql_literal(BY_FOLDER["postgresql"], "Ea H'leo"), "'Ea H''leo'")

    def test_sql_server_strings_are_unicode_literals(self):
        self.assertEqual(export_db.sql_literal(BY_FOLDER["sqlserver"], "Cư M'gar"), "N'Cư M''gar'")

    def test_null_and_booleans_per_dialect(self):
        self.assertEqual(export_db.sql_literal(BY_FOLDER["oracle"], None), "NULL")
        self.assertEqual(export_db.sql_literal(BY_FOLDER["postgresql"], True), "TRUE")
        self.assertEqual(export_db.sql_literal(BY_FOLDER["mysql"], False), "FALSE")
        for folder in ("sqlserver", "oracle", "sqlite"):
            self.assertEqual(export_db.sql_literal(BY_FOLDER[folder], True), "1")
            self.assertEqual(export_db.sql_literal(BY_FOLDER[folder], False), "0")

    def test_backslash_is_refused(self):
        with self.assertRaises(ValueError):
            export_db.sql_literal(BY_FOLDER["mysql"], "a\\b")


class BatchTest(unittest.TestCase):
    def test_multi_row_dialects_split_into_batches(self):
        sql = export_db.import_data_sql(BY_FOLDER["postgresql"], [record()] * 1201)
        self.assertEqual(sql.count(f"INSERT INTO {export_db.TABLE} ("), 3)

    def test_oracle_writes_one_statement_per_row(self):
        sql = export_db.import_data_sql(BY_FOLDER["oracle"], [record()] * 7)
        self.assertEqual(sql.count(f"INSERT INTO {export_db.TABLE} ("), 7)
        self.assertNotIn("),\n(", sql)

    def test_sql_server_batches_stay_under_its_1000_row_limit(self):
        self.assertLessEqual(BY_FOLDER["sqlserver"].batch, 1000)


class SqliteRoundTripTest(unittest.TestCase):
    def test_records_survive_create_and_import(self):
        island = record(old_ward_code=None, old_ward_name=None, old_ward_type=None,
                        old_district_name="Bạch Long Vĩ", is_pre_2025=False)
        quoted = record(old_ward_name="Ea H'leo", is_pre_2025=False)
        records = [record(), island, quoted]
        d = BY_FOLDER["sqlite"]
        db = sqlite3.connect(":memory:")
        db.executescript(export_db.create_tables_sql(d))
        db.executescript(export_db.import_data_sql(d, records))
        got = db.execute(f"SELECT {', '.join(PUBLIC_COLUMNS)} FROM {export_db.TABLE} ORDER BY id").fetchall()
        expected = [tuple(int(v) if isinstance(v, bool) else v for v in r.values()) for r in records]
        self.assertEqual(got, expected)
        self.assertEqual(db.execute(f"SELECT dataset_version FROM {export_db.META_TABLE}").fetchall(),
                         [(DATASET_VERSION,)])

    def test_is_pre_2025_rejects_other_values(self):
        db = sqlite3.connect(":memory:")
        db.executescript(export_db.create_tables_sql(BY_FOLDER["sqlite"]))
        sql = export_db.import_data_sql(BY_FOLDER["sqlite"], [record()]).replace("'Thành phố', 1)", "'Thành phố', 2)")
        with self.assertRaises(sqlite3.IntegrityError):
            db.executescript(sql)


class WriteAllTest(unittest.TestCase):
    def test_writes_every_folder_and_bom_only_for_sql_server(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = export_db.write_all([record()], tmp)
            folders = {p.parent.name for p in paths}
            self.assertEqual(folders, {"postgresql", "mysql", "sqlserver", "oracle", "sqlite", "mongodb"})
            for p in paths:
                starts_with_bom = p.read_bytes().startswith(b"\xef\xbb\xbf")
                self.assertEqual(starts_with_bom, p.parent.name == "sqlserver" and p.suffix == ".sql", p)


if __name__ == "__main__":
    unittest.main()
