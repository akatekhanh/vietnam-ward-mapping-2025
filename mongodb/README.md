# MongoDB: Vietnam Ward Mapping 2025

MongoDB imports the JSON file directly: [`../json/ward_mapping_2025.json`](../json/ward_mapping_2025.json)
is an array of 11,838 documents, one per (old ward, new ward) pair. Dataset v1.0.0,
released 2026-12-12.

## Quick start

```sh
mongoimport --uri "mongodb://localhost:27017/vn" --collection ward_mapping_2025 \
  --jsonArray --file ../json/ward_mapping_2025.json
mongosh "mongodb://localhost:27017/vn" create_indexes.js
```

## Notes

- Codes are strings that keep their leading zeros (`"00004"`); empty cells are `null`;
  `is_pre_2025` is a boolean.
- [`create_indexes.js`](create_indexes.js) adds the same indexes as the SQL scripts.

```js
// Every new ward an old ward code now belongs to
db.ward_mapping_2025.distinct("new_ward_code", { old_ward_code: "27403" })
```

Column meanings, sample queries and caveats: see the [main README](../README.md#table-schema).
