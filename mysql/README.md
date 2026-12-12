# MySQL / MariaDB: Vietnam Ward Mapping 2025

Import scripts for MySQL / MariaDB. Dataset v1.0.0, released 2026-12-12.

## Files

| File | Content |
|---|---|
| [`mysql_CreateTables_ward_mapping_2025.sql`](mysql_CreateTables_ward_mapping_2025.sql) | Creates `ward_mapping_2025` (with indexes on the old and new ward codes and the old names) and `ward_mapping_2025_metadata` |
| [`mysql_ImportData_ward_mapping_2025.sql`](mysql_ImportData_ward_mapping_2025.sql) | 11,838 rows of `ward_mapping_2025`, in one transaction, and the single `ward_mapping_2025_metadata` row |

## Quick start

```sh
mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql_CreateTables_ward_mapping_2025.sql
mysql -u <user> -p --default-character-set=utf8mb4 <database> < mysql_ImportData_ward_mapping_2025.sql
```

## Notes

- Tables use `utf8mb4_bin`, so names compare exactly. The default `_ci` collations treat `Hà` and `Hạ` as equal, which would match the wrong ward.

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
