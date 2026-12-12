# PostgreSQL: Vietnam Ward Mapping 2025

Import scripts for PostgreSQL. Dataset v1.0.0, released 2026-12-12.

## Files

| File | Content |
|---|---|
| [`postgresql_CreateTables_ward_mapping_2025.sql`](postgresql_CreateTables_ward_mapping_2025.sql) | Creates `ward_mapping_2025` (with indexes on the old and new ward codes and the old names) and `ward_mapping_2025_metadata` |
| [`postgresql_ImportData_ward_mapping_2025.sql`](postgresql_ImportData_ward_mapping_2025.sql) | 11,838 rows of `ward_mapping_2025`, in one transaction, and the single `ward_mapping_2025_metadata` row |

## Quick start

```sh
psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql_CreateTables_ward_mapping_2025.sql
psql -U <user> -d <database> -v ON_ERROR_STOP=1 -f postgresql_ImportData_ward_mapping_2025.sql
```

## Notes

- Load it into the same database as vietnamese-provinces-database to join on `wards.code` and `provinces.code`.

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
