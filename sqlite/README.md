# SQLite: Vietnam Ward Mapping 2025

Import scripts for SQLite. Dataset v1.0.0, released 2026-12-12.

## Files

| File | Content |
|---|---|
| [`sqlite_CreateTables_ward_mapping_2025.sql`](sqlite_CreateTables_ward_mapping_2025.sql) | Creates `ward_mapping_2025` (with indexes on the old and new ward codes and the old names) and `ward_mapping_2025_metadata` |
| [`sqlite_ImportData_ward_mapping_2025.sql`](sqlite_ImportData_ward_mapping_2025.sql) | 11,838 rows of `ward_mapping_2025`, in one transaction, and the single `ward_mapping_2025_metadata` row |

## Quick start

```sh
sqlite3 ward_mapping.db < sqlite_CreateTables_ward_mapping_2025.sql
sqlite3 ward_mapping.db < sqlite_ImportData_ward_mapping_2025.sql
```

## Notes

- `is_pre_2025` is an INTEGER, 0 or 1.
- Python: `sqlite3.connect('ward_mapping.db')` reads the result with no extra package.

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
