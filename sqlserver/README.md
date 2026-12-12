# SQL Server: Vietnam Ward Mapping 2025

Import scripts for SQL Server. Dataset v1.0.0, released 2026-12-12.

## Files

| File | Content |
|---|---|
| [`mssql_CreateTables_ward_mapping_2025.sql`](mssql_CreateTables_ward_mapping_2025.sql) | Creates `ward_mapping_2025` (with indexes on the old and new ward codes and the old names) and `ward_mapping_2025_metadata` |
| [`mssql_ImportData_ward_mapping_2025.sql`](mssql_ImportData_ward_mapping_2025.sql) | 11,838 rows of `ward_mapping_2025`, in one transaction, and the single `ward_mapping_2025_metadata` row |

## Quick start

```sh
sqlcmd -S <server> -d <database> -U <user> -P <password> -f 65001 -i mssql_CreateTables_ward_mapping_2025.sql
sqlcmd -S <server> -d <database> -U <user> -P <password> -f 65001 -i mssql_ImportData_ward_mapping_2025.sql
```

## Notes

- Text columns are `nvarchar` and every string is an `N'...'` literal, so Vietnamese survives any database collation.
- The files are UTF-8 with a BOM, which SQL Server Management Studio and `sqlcmd` both detect; `-f 65001` makes `sqlcmd` read UTF-8 either way.
- `is_pre_2025` is a `bit` (0 or 1).

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
