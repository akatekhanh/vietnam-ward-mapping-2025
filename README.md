<p align="center">
  <img src="docs/assets/banner.svg" alt="Vietnam Ward Mapping 2025: 63 to 34 provinces, 3 to 2 levels, 10,035 to 3,321 wards" width="100%" />
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webuild-community/badge/master/svg/made.svg" alt="Made in Vietnam" />
  <a href="https://github.com/akatekhanh/vietnam-ward-mapping-2025/releases/latest"><img src="https://img.shields.io/github/v/release/akatekhanh/vietnam-ward-mapping-2025?label=dataset" alt="Latest release" /></a>
  <a href="https://github.com/akatekhanh/vietnam-ward-mapping-2025/actions/workflows/ci.yml"><img src="https://github.com/akatekhanh/vietnam-ward-mapping-2025/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/thanglequoc/vietnamese-provinces-database"><img src="https://img.shields.io/badge/new%20codes-vietnamese--provinces--database%20v5.2.0-2f6f9f" alt="New codes match vietnamese-provinces-database v5.2.0" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/akatekhanh/vietnam-ward-mapping-2025" alt="License" /></a>
</p>

<p align="center"><b>English</b> · <a href="README_vi.md">Tiếng Việt</a></p>

# Vietnam Ward Mapping 2025

Old Vietnamese addresses → new ones, after the administrative reform of 1 July 2025.
One table tells you which new ward every old ward now belongs to. It ships as CSV and JSON,
and as ready-to-run import scripts for PostgreSQL, MySQL, SQL Server, Oracle, SQLite and MongoDB.

If this saves you a data migration, please give it a ⭐. It helps the next team with the
same problem find it.

## Overview

On 1 July 2025 Vietnam went from 63 provinces to 34, removed the district level, and merged
10,035 wards, communes and townships into 3,321 wards, communes and special zones. Every
address stored before that date (customer records, shipping addresses, HR files, KYC data)
still reads province → district → ward. This repository maps each of them to its new
province → ward.

| Old address | New address |
|---|---|
| Phường Lê Hồng Phong, Thành phố Thái Bình, Tỉnh Thái Bình | Phường Thái Bình, Tỉnh Hưng Yên |
| Huyện Côn Đảo, Tỉnh Bà Rịa - Vũng Tàu | Đặc khu Côn Đảo, Thành phố Hồ Chí Minh |
| Phường 9, Quận 8, Thành phố Hồ Chí Minh (merged into Hưng Phú on 1 Jan 2025) | Phường Chánh Hưng, Thành phố Hồ Chí Minh |
| Phường Điện Biên, Quận Ba Đình, Hà Nội (split) | Ba Đình, Hoàn Kiếm, Ô Chợ Dừa or Văn Miếu - Quốc Tử Giám |

What you get:

- **Complete.** All 10,035 old wards of 63 provinces, plus the 5 island districts that had no
  wards, mapped to all 3,321 new wards of 34 provinces. Nothing missing, no duplicate rows.
- **Older names too.** 1,179 ward names that disappeared in the 2023–2025 mergers still resolve,
  so addresses written before 2025 still convert.
- **Splits are explicit.** The 442 old wards that were divided between several new wards get one
  row per new ward, so you never silently pick the wrong one.
- **Official codes.** GSO codes on both sides. The new codes are the same as in
  [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database) v5.2.0,
  so this table joins straight onto its `wards` and `provinces` tables.
- **Traceable.** Each row comes from the text of the National Assembly Standing Committee
  resolutions, copied into [`refs/`](refs/). Every decision the build had to infer is listed in
  [`docs/ward_mapping_2025_review.txt`](docs/ward_mapping_2025_review.txt).

This is not an official source. For anything with legal weight, check the resolution itself.

## Download

| Format | Files |
|---|---|
| CSV | [`csv/ward_mapping_2025.csv`](csv/ward_mapping_2025.csv) (UTF-8 with BOM, opens correctly in Excel) |
| JSON | [`json/ward_mapping_2025.json`](json/ward_mapping_2025.json) (array of objects, one per line) |
| PostgreSQL | [`postgresql/`](postgresql/) |
| MySQL / MariaDB | [`mysql/`](mysql/) |
| SQL Server | [`sqlserver/`](sqlserver/) |
| Oracle | [`oracle/`](oracle/) |
| SQLite | [`sqlite/`](sqlite/) |
| MongoDB | [`mongodb/`](mongodb/) (imports the JSON file) |

Each release also has a zip per format on the
[Releases page](https://github.com/akatekhanh/vietnam-ward-mapping-2025/releases/latest).
Watch the repository's releases to hear about corrections.

[`csv/ward_mapping_2025_compat.csv`](csv/ward_mapping_2025_compat.csv) is a 13-column variant with
names only and no codes: every value quoted, NULL as an empty field, an always-empty
`new_district_*` pair and an `ingestion_timestamp`. It is kept for tables already in that shape.

## Installation

Every SQL folder has a `CreateTables` script and an `ImportData` script. Run them in that order.

```sh
# PostgreSQL
psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql/postgresql_CreateTables_ward_mapping_2025.sql
psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql/postgresql_ImportData_ward_mapping_2025.sql

# MySQL / MariaDB
mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql/mysql_CreateTables_ward_mapping_2025.sql
mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql/mysql_ImportData_ward_mapping_2025.sql

# SQLite
sqlite3 ward_mapping.db < sqlite/sqlite_CreateTables_ward_mapping_2025.sql
sqlite3 ward_mapping.db < sqlite/sqlite_ImportData_ward_mapping_2025.sql
```

SQL Server, Oracle and MongoDB need a flag or two for Unicode; see the README in
[`sqlserver/`](sqlserver/), [`oracle/`](oracle/) and [`mongodb/`](mongodb/).

Python, with no database:

```python
import pandas as pd

m = pd.read_csv("csv/ward_mapping_2025.csv", dtype=str, keep_default_na=False)
```

Read every column as text: codes keep their leading zeros (`00004`, `001`, `01`).

## Table schema

### `ward_mapping_2025`

One row per (old ward, new ward) pair. The CSV and JSON files have the same columns without `id`.

| Column | Meaning |
|---|---|
| `id` | Row number, from 1. Not stable between releases; join on the codes instead. |
| `old_ward_code` | GSO code of the old ward, 5 digits. Empty for the 5 island districts that had no wards. |
| `old_ward_name` | Old ward name without its type: `Trúc Bạch`, `9` (for Phường 9). |
| `old_ward_type` | `Phường`, `Xã` or `Thị trấn`. |
| `old_district_code` | GSO code of the old district, 3 digits. |
| `old_district_name` | Old district name without its type: `Ba Đình`, `8` (for Quận 8). |
| `old_district_type` | `Quận`, `Huyện`, `Thị xã` or `Thành phố`. |
| `old_province_code` | GSO code of the old province, 2 digits. |
| `old_province_name` | Old province name without its type: `Hà Nội`, `Thái Bình`. |
| `old_province_type` | `Tỉnh` or `Thành phố`. |
| `new_ward_code` | GSO code of the new ward, 5 digits. Same as `wards.code` in vietnamese-provinces-database. |
| `new_ward_name` | New ward name without its type. |
| `new_ward_type` | `Phường`, `Xã` or `Đặc khu`. |
| `new_province_code` | GSO code of the new province, 2 digits. Same as `provinces.code` in vietnamese-provinces-database. |
| `new_province_name` | New province name without its type. |
| `new_province_type` | `Tỉnh` or `Thành phố`. |
| `is_pre_2025` | `false`: the old ward is in the GSO list of 18 July 2025, the list just before the reform. `true`: a name merged away between April 2023 and June 2025; its district, province and codes are the ones it had then. |

Data preview:

| old_ward_code | old_ward_name | old_district_name | old_province_name | new_ward_code | new_ward_name | new_province_name | is_pre_2025 |
|---|---|---|---|---|---|---|---|
| 00004 | Trúc Bạch | Ba Đình | Hà Nội | 00004 | Ba Đình | Hà Nội | false |
| 00010 | Nguyễn Trung Trực | Ba Đình | Hà Nội | 00004 | Ba Đình | Hà Nội | true |
| 27403 | Hưng Phú | 8 | Hồ Chí Minh | 27418 | Chánh Hưng | Hồ Chí Minh | false |
| 27403 | 9 | 8 | Hồ Chí Minh | 27418 | Chánh Hưng | Hồ Chí Minh | true |

Three things to know before you join:

1. **A split old ward has several rows**, one per new ward. Joining your addresses straight onto
   this table duplicates the addresses in those wards. To pick one new ward you need more than the
   ward: a street name or coordinates.
2. **A renamed ward has a row per name**, with the same code (Văn Miếu, later Văn Miếu - Quốc Tử
   Giám, are both `00181`). Joining on codes, use `DISTINCT` on the new code.
3. **Names follow the GSO list exactly**, including its mix of `Hoà` and `Hòa`. Normalise to
   Unicode NFC and one tone-mark style before joining on names, or join on codes if you have them.

### `ward_mapping_2025_metadata`

A single row: `dataset_version` (for example `v1.0.0`) and `released_at`, so you can tell which
release a database holds.

## Sample queries

The new ward(s) for an old ward code:

```sql
SELECT DISTINCT new_ward_code, new_ward_type, new_ward_name, new_province_name
FROM ward_mapping_2025
WHERE old_ward_code = '27403';
```

The same, by name (Phường 9, Quận 8, Thành phố Hồ Chí Minh):

```sql
SELECT DISTINCT new_ward_type, new_ward_name, new_province_name
FROM ward_mapping_2025
WHERE old_province_name = 'Hồ Chí Minh'
  AND old_district_type = 'Quận' AND old_district_name = '8'
  AND old_ward_type = 'Phường' AND old_ward_name = '9';
```

Old wards that were split, and how many ways:

```sql
SELECT old_ward_code, old_ward_name, old_district_name, old_province_name,
       COUNT(DISTINCT new_ward_code) AS new_wards
FROM ward_mapping_2025
WHERE is_pre_2025 = FALSE   -- 0 on SQL Server, Oracle and SQLite
GROUP BY old_ward_code, old_ward_name, old_district_name, old_province_name
HAVING COUNT(DISTINCT new_ward_code) > 1
ORDER BY new_wards DESC;
```

Everything that went into one new ward:

```sql
SELECT old_ward_type, old_ward_name, old_district_type, old_district_name, is_pre_2025
FROM ward_mapping_2025
WHERE new_ward_code = '27418'
ORDER BY old_ward_code;
```

Migrate a table that stores old ward codes, leaving split wards for review (PostgreSQL):

```sql
WITH one_to_one AS (
  SELECT old_ward_code, MIN(new_ward_code) AS new_ward_code
  FROM ward_mapping_2025
  WHERE old_ward_code IS NOT NULL
  GROUP BY old_ward_code
  HAVING COUNT(DISTINCT new_ward_code) = 1
)
UPDATE customers AS c
SET ward_code = o.new_ward_code
FROM one_to_one AS o
WHERE c.ward_code = o.old_ward_code;
```

With [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database)
in the same database, add its full names and postal codes:

```sql
SELECT m.old_ward_name, m.old_district_name, w.full_name, w.postal_code, p.full_name AS province
FROM ward_mapping_2025 m
JOIN wards w ON w.code = m.new_ward_code
JOIN provinces p ON p.code = w.province_code
WHERE m.old_ward_code = '27403';
```

## How it is built

1. **Wards in the list of 18 July 2025.** Each new ward has a "formed from" paragraph in its
   resolution (resolutions 1654–1687/NQ-UBTVQH15, as published on sapnhap.bando.com.vn). The build
   splits that paragraph into old ward names and matches them against the GSO list. When a name
   fits several old wards, it decides by: the district the text names; the district of the new
   ward's other predecessors; distance. The few old wards the text never names fall back to the
   converter of [vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits).
2. **Older names (`is_pre_2025`).** From 7 GSO lists between April 2023 and March 2025 (via
   [dvhcvn](https://github.com/daohoangson/dvhcvn)), the build takes every ward missing from the
   18 July 2025 list and finds the ward that replaced it: by GSO code, by the merged-names table of
   vietnamadminunits, by the same name in the same districts, and in 5 cases by hand from the
   resolution text (`OVERRIDES` in [`src/pre2025_names.py`](src/pre2025_names.py)). It then follows
   that ward to its new ward.

Validation, run on every push by [CI](.github/workflows/ci.yml):

- Every old and every new ward is present; no duplicate rows; CSV, JSON and all SQL scripts hold
  the same rows. The SQLite scripts are imported for real, the PostgreSQL and MySQL ones into
  real servers.
- Quận 8 (Hồ Chí Minh) matches resolution 1685/NQ-UBTVQH15, and 42 older Hồ Chí Minh names match
  the list in resolution 1278/NQ-UBTVQH15. Hard same-name cases in Tuyên Quang, Hải Phòng and Cần
  Thơ were checked against the resolution text.
- In 30 places this table differs from the vietnamadminunits converter; it follows the official
  text, and the review file lists each one.

## Limitations

- **Split wards** tell you which new wards are possible, not which one a given address went to.
- **Older names** may miss some wards split outside Hồ Chí Minh, because the merged-names table
  often records only one side. Hồ Chí Minh was checked in full.
- **Names start in April 2023.** Wards merged in 2019–2021 are not included.
- **New ward types are current ones.** 22 communes in Bắc Ninh and Đồng Nai became wards after
  1 July 2025; the review file lists them.
- **Old names and types follow GSO**, except three type errors fixed by hand (Phường 5 and
  Phường 15 of Phú Nhuận, and Ngọc Lặc township, listed by GSO as communes).
- One older name (Trung Tự, Hà Nội) points to two different wards in two sources; both are kept.

## Rebuild

Python 3, standard library only. The inputs are pinned in [`sources/`](sources/), so no
network is needed.

```sh
python3 src/build_ward_mapping_2025.py              # about 1.5 minutes; rewrites every format
python3 src/build_ward_mapping_2025.py old.csv      # also compare with a mapping in the compat format
python3 -m unittest discover -s tests               # checks the result
python3 tools/fetch_refs.py                         # downloads any missing resolution text
```

`ingestion_timestamp` in the compat CSV is the build time; set `SOURCE_DATE_EPOCH` to fix it.

## FAQ

### Why are there 11,838 rows and not 10,035?

10,035 is the number of old wards. Split wards add a row per extra new ward, older names add
1,267 rows, and the 5 island districts add one each.

### Does this replace vietnamese-provinces-database?

No, it works alongside it. That project is the reference list of the new units, with names in
English, postal codes and boundaries. This one is the bridge from the old units to the new
ones. Its maintainer has said they don't plan to build an old-to-new converter
([#112](https://github.com/thanglequoc/vietnamese-provinces-database/issues/112),
[#182](https://github.com/thanglequoc/vietnamese-provinces-database/issues/182)), so this repository
fills that gap using the same codes.

### How is this different from other converters?

It builds on vietnamadminunits' data and adds three things: it follows the resolution text where
the two disagree (30 wards), it covers names merged away in 2023–2025, and it ships as import
scripts for six databases rather than as a library for one language.

### Can I use it in a commercial product?

The repository is GPL-3.0 because part of its data comes from dvhcvn, which is GPL-3.0. Using it
inside your own systems doesn't oblige you to publish anything. If you redistribute the data, as a
file or inside software you ship, GPL-3.0 applies to it. This is not legal advice.

### I found a wrong mapping

Please [open an issue](https://github.com/akatekhanh/vietnam-ward-mapping-2025/issues/new/choose)
with the old ward, the new ward you expected, and the resolution (number and article) that says so.

## Sources and license

- Old wards (GSO list of 18 July 2025), the "formed from" text (sapnhap.bando.com.vn), the
  converter and the merged-names table:
  [vietnamadminunits](https://github.com/tranngocminhhieu/vietnamadminunits) (MIT).
- New wards and provinces: [vietnamese-provinces-database](https://github.com/thanglequoc/vietnamese-provinces-database) (MIT).
- GSO lists from 2023 to 2025: [dvhcvn](https://github.com/daohoangson/dvhcvn) (GPL-3.0).
- Resolution text: Đại biểu Nhân dân newspaper (daibieunhandan.vn). Legal texts are not protected
  by copyright under Article 15 of Vietnam's Law on Intellectual Property; see [`refs/README.md`](refs/README.md).

Each source file and its pinned commit: [`sources/README.md`](sources/README.md). Because part of
the data comes from dvhcvn, the whole repository, code and data, is released under
[GPL-3.0](LICENSE).

## Contributors

<a href="https://github.com/akatekhanh/vietnam-ward-mapping-2025/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=akatekhanh/vietnam-ward-mapping-2025" alt="Contributors" />
</a>

## Star history

[![Star History Chart](https://api.star-history.com/svg?repos=akatekhanh/vietnam-ward-mapping-2025&type=Date)](https://www.star-history.com/#akatekhanh/vietnam-ward-mapping-2025&Date)
