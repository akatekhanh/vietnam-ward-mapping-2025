"""Database import scripts, one folder per database, in the layout of
vietnamese-provinces-database: <folder>/<prefix>_CreateTables_ward_mapping_2025.sql
and <folder>/<prefix>_ImportData_ward_mapping_2025.sql, a README per folder,
and a MongoDB folder that imports json/ward_mapping_2025.json.

Records here are the public records: one dict per row, keyed by
export.PUBLIC_COLUMNS, codes as zero-padded strings, empty cells None,
is_pre_2025 a bool."""

from dataclasses import dataclass
from pathlib import Path

from export import PUBLIC_COLUMNS
from version import DATASET_VERSION, RELEASED_AT, REPO_URL

TABLE = "ward_mapping_2025"
META_TABLE = "ward_mapping_2025_metadata"
NULLABLE = {"old_ward_code", "old_ward_name", "old_ward_type"}   # empty for the 5 island districts
INDEXES = [                                                       # names short enough for old Oracle (30)
    ("idx_wm2025_old_ward", ["old_ward_code"]),
    ("idx_wm2025_old_district", ["old_district_code"]),
    ("idx_wm2025_new_ward", ["new_ward_code"]),
    ("idx_wm2025_old_names", ["old_province_name", "old_district_name", "old_ward_name"]),
]


@dataclass(frozen=True)
class Dialect:
    folder: str
    title: str
    prefix: str
    varchar: str            # type of a text column; {n} is the length
    integer: str
    boolean: str
    date: str
    true: str
    false: str
    date_literal: str       # {d} is YYYY-MM-DD
    batch: int              # rows per INSERT; 1 means one statement per row
    preamble: tuple = ()
    begin: str = ""
    commit: str = "COMMIT;"
    unicode_prefix: str = ""
    table_options: str = ""
    bool_check: bool = False
    bom: bool = False
    quickstart: str = ""
    notes: tuple = ()

    def text(self, n):
        return self.varchar.format(n=n)


DIALECTS = [
    Dialect(
        folder="postgresql", title="PostgreSQL", prefix="postgresql",
        varchar="varchar({n})", integer="integer", boolean="boolean", date="date",
        true="TRUE", false="FALSE", date_literal="DATE '{d}'", batch=500,
        preamble=("SET client_encoding = 'UTF8';",), begin="BEGIN;",
        quickstart=("psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql_CreateTables_ward_mapping_2025.sql\n"
                    "psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql_ImportData_ward_mapping_2025.sql"),
        notes=("Load it into the same database as vietnamese-provinces-database to join on "
               "`wards.code` and `provinces.code`.",),
    ),
    Dialect(
        folder="mysql", title="MySQL / MariaDB", prefix="mysql",
        varchar="varchar({n})", integer="integer", boolean="boolean", date="date",
        true="TRUE", false="FALSE", date_literal="DATE '{d}'", batch=500,
        preamble=("SET NAMES utf8mb4;",), begin="START TRANSACTION;",
        table_options=" ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin",
        quickstart=("mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql_CreateTables_ward_mapping_2025.sql\n"
                    "mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql_ImportData_ward_mapping_2025.sql"),
        notes=("Tables use `utf8mb4_bin`, so names compare exactly. The default `_ci` collations "
               "treat `Hà` and `Hạ` as equal, which would match the wrong ward.",),
    ),
    Dialect(
        folder="sqlserver", title="SQL Server", prefix="mssql",
        varchar="nvarchar({n})", integer="int", boolean="bit", date="date",
        true="1", false="0", date_literal="'{d}'", batch=500,
        preamble=("SET NOCOUNT ON;",), begin="BEGIN TRANSACTION;",
        unicode_prefix="N", bom=True,
        quickstart=("sqlcmd -S <server> -d <database> -U <user> -P <password> -f 65001 -i mssql_CreateTables_ward_mapping_2025.sql\n"
                    "sqlcmd -S <server> -d <database> -U <user> -P <password> -f 65001 -i mssql_ImportData_ward_mapping_2025.sql"),
        notes=("Text columns are `nvarchar` and every string is an `N'...'` literal, so Vietnamese "
               "survives any database collation.",
               "The files are UTF-8 with a BOM, which SQL Server Management Studio and `sqlcmd` "
               "both detect; `-f 65001` makes `sqlcmd` read UTF-8 either way.",
               "`is_pre_2025` is a `bit` (0 or 1)."),
    ),
    Dialect(
        folder="oracle", title="Oracle", prefix="oracle",
        varchar="VARCHAR2({n} CHAR)", integer="NUMBER(10)", boolean="NUMBER(1)", date="DATE",
        true="1", false="0", date_literal="DATE '{d}'", batch=1,
        preamble=("SET DEFINE OFF;",), bool_check=True,
        quickstart=("export NLS_LANG=AMERICAN_AMERICA.AL32UTF8\n"
                    "sqlplus <user>/<password>@<service> @oracle_CreateTables_ward_mapping_2025.sql\n"
                    "sqlplus <user>/<password>@<service> @oracle_ImportData_ward_mapping_2025.sql"),
        notes=("Needs a Unicode database character set (AL32UTF8, the default since Oracle 12.2). "
               "Set `NLS_LANG` as above so SQL*Plus sends the file as UTF-8.",
               "One `INSERT` per row, which every Oracle version accepts; `is_pre_2025` is 0 or 1."),
    ),
    Dialect(
        folder="sqlite", title="SQLite", prefix="sqlite",
        varchar="TEXT", integer="INTEGER", boolean="INTEGER", date="TEXT",
        true="1", false="0", date_literal="'{d}'", batch=500,
        begin="BEGIN TRANSACTION;", bool_check=True,
        quickstart=("sqlite3 ward_mapping.db < sqlite_CreateTables_ward_mapping_2025.sql\n"
                    "sqlite3 ward_mapping.db < sqlite_ImportData_ward_mapping_2025.sql"),
        notes=("`is_pre_2025` is an INTEGER, 0 or 1.",
               "Python: `sqlite3.connect('ward_mapping.db')` reads the result with no extra package."),
    ),
]


def sql_literal(d, v):
    """One value as a SQL literal in dialect d. Strings double their quotes;
    a backslash is refused, because MySQL reads it as an escape."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return d.true if v else d.false
    if isinstance(v, int):
        return str(v)
    if "\\" in v:
        raise ValueError(f"backslash in {v!r}")
    return d.unicode_prefix + "'" + v.replace("'", "''") + "'"


def create_tables_sql(d):
    def column(c):
        if c == "is_pre_2025":
            kind = d.boolean
        elif c.endswith("_code"):
            kind = d.text(20)
        elif c.endswith("_type"):
            kind = d.text(50)
        else:
            kind = d.text(100)
        return f"\t{c} {kind} {'NULL' if c in NULLABLE else 'NOT NULL'},"
    lines = [f"-- DROP TABLE {META_TABLE};", f"-- DROP TABLE {TABLE};", "",
             f"-- CREATE {TABLE} TABLE: one row per (old ward, new ward) pair",
             f"CREATE TABLE {TABLE} (", f"\tid {d.integer} NOT NULL,"]
    lines += [column(c) for c in PUBLIC_COLUMNS]
    if d.bool_check:
        lines.append(f"\tCONSTRAINT {TABLE}_pre_2025_chk CHECK (is_pre_2025 IN (0, 1)),")
    lines += [f"\tCONSTRAINT {TABLE}_pkey PRIMARY KEY (id)", f"){d.table_options};", ""]
    lines += [f"CREATE INDEX {name} ON {TABLE}({', '.join(cols)});" for name, cols in INDEXES]
    lines += ["", f"-- CREATE {META_TABLE} TABLE (single row: which release is installed)",
              f"CREATE TABLE {META_TABLE} (",
              f"\tdataset_version {d.text(50)} NOT NULL,",
              f"\treleased_at {d.date} NOT NULL",
              f"){d.table_options};", ""]
    return "\n".join(lines)


def import_data_sql(d, records):
    """INSERT statements for every record (id = position, from 1) and the
    metadata row, inside one transaction where the dialect has one."""
    columns = ["id"] + PUBLIC_COLUMNS
    head = f"INSERT INTO {TABLE} ({', '.join(columns)}) VALUES"

    def values(i, r):
        return "(" + ", ".join([str(i)] + [sql_literal(d, r[c]) for c in PUBLIC_COLUMNS]) + ")"
    lines = [f"/* === Vietnam Ward Mapping 2025 for {d.title} === */",
             f"/* Dataset {DATASET_VERSION}, released {RELEASED_AT} */",
             f"/* {len(records)} rows. Source and documentation: {REPO_URL} */",
             "/* License: GPL-3.0 */", ""]
    lines += list(d.preamble)
    if d.begin:
        lines.append(d.begin)
    lines += ["", f"-- DATA for {TABLE} --"]
    numbered = list(enumerate(records, start=1))
    for start in range(0, len(numbered), d.batch):
        chunk = numbered[start:start + d.batch]
        if d.batch == 1:
            lines += [f"{head} {values(i, r)};" for i, r in chunk]
        else:
            lines += [head, ",\n".join(values(i, r) for i, r in chunk) + ";"]
    lines += ["", f"-- DATA for {META_TABLE} --",
              f"INSERT INTO {META_TABLE} (dataset_version, released_at) VALUES "
              f"({sql_literal(d, DATASET_VERSION)}, {d.date_literal.format(d=RELEASED_AT)});",
              "", d.commit, ""]
    return "\n".join(lines)


def folder_readme(d, n):
    create = f"{d.prefix}_CreateTables_{TABLE}.sql"
    data = f"{d.prefix}_ImportData_{TABLE}.sql"
    notes = "".join(f"- {x}\n" for x in d.notes)
    return f"""# {d.title}: Vietnam Ward Mapping 2025

Import scripts for {d.title}. Dataset {DATASET_VERSION}, released {RELEASED_AT}.

## Files

| File | Content |
|---|---|
| [`{create}`]({create}) | Creates `{TABLE}` (with indexes on the old and new ward codes and the old names) and `{META_TABLE}` |
| [`{data}`]({data}) | {n:,} rows of `{TABLE}`, in one transaction, and the single `{META_TABLE}` row |

## Quick start

```sh
{d.quickstart}
```

## Notes

{notes}
Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
"""


MONGO_INDEXES = "\n".join(
    f"db.{TABLE}.createIndex({{ {', '.join(f'{c}: 1' for c in cols)} }}, {{ name: \"{name}\" }});"
    for name, cols in INDEXES)


def mongodb_readme(n):
    return f"""# MongoDB: Vietnam Ward Mapping 2025

MongoDB imports the JSON file directly: [`../json/ward_mapping_2025.json`](../json/ward_mapping_2025.json)
is an array of {n:,} documents, one per (old ward, new ward) pair. Dataset {DATASET_VERSION},
released {RELEASED_AT}.

## Quick start

```sh
mongoimport --uri "mongodb://localhost:27017/vn" --collection {TABLE} \\
  --jsonArray --file ../json/ward_mapping_2025.json
mongosh "mongodb://localhost:27017/vn" create_indexes.js
```

## Notes

- Codes are strings that keep their leading zeros (`"00004"`); empty cells are `null`;
  `is_pre_2025` is a boolean.
- [`create_indexes.js`](create_indexes.js) adds the same indexes as the SQL scripts.

```js
// Every new ward an old ward code now belongs to
db.{TABLE}.distinct("new_ward_code", {{ old_ward_code: "27403" }})
```

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
"""


def write_all(records, root):
    """Every database folder under root. Returns the paths written."""
    root = Path(root)
    written = []

    def put(path, text, bom=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="\n") as f:
            f.write(text)
        written.append(path)
    for d in DIALECTS:
        folder = root / d.folder
        put(folder / f"{d.prefix}_CreateTables_{TABLE}.sql", create_tables_sql(d), d.bom)
        put(folder / f"{d.prefix}_ImportData_{TABLE}.sql", import_data_sql(d, records), d.bom)
        put(folder / "README.md", folder_readme(d, len(records)))
    put(root / "mongodb" / "create_indexes.js",
        f"// Indexes for the {TABLE} collection: run with mongosh <uri> create_indexes.js\n"
        + MONGO_INDEXES + "\n")
    put(root / "mongodb" / "README.md", mongodb_readme(len(records)))
    return written
