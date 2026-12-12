# Oracle: Vietnam Ward Mapping 2025

Import scripts for Oracle. Dataset v1.0.0, released 2026-12-12.

## Files

| File | Content |
|---|---|
| [`oracle_CreateTables_ward_mapping_2025.sql`](oracle_CreateTables_ward_mapping_2025.sql) | Creates `ward_mapping_2025` (with indexes on the old and new ward codes and the old names) and `ward_mapping_2025_metadata` |
| [`oracle_ImportData_ward_mapping_2025.sql`](oracle_ImportData_ward_mapping_2025.sql) | 11,838 rows of `ward_mapping_2025`, in one transaction, and the single `ward_mapping_2025_metadata` row |

## Quick start

```sh
export NLS_LANG=AMERICAN_AMERICA.AL32UTF8
sqlplus <user>/<password>@<service> @oracle_CreateTables_ward_mapping_2025.sql
sqlplus <user>/<password>@<service> @oracle_ImportData_ward_mapping_2025.sql
```

## Notes

- Needs a Unicode database character set (AL32UTF8, the default since Oracle 12.2). Set `NLS_LANG` as above so SQL*Plus sends the file as UTF-8.
- One `INSERT` per row, which every Oracle version accepts; `is_pre_2025` is 0 or 1.

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
