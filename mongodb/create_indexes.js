// Indexes for the ward_mapping_2025 collection: run with mongosh <uri> create_indexes.js
db.ward_mapping_2025.createIndex({ old_ward_code: 1 }, { name: "idx_wm2025_old_ward" });
db.ward_mapping_2025.createIndex({ old_district_code: 1 }, { name: "idx_wm2025_old_district" });
db.ward_mapping_2025.createIndex({ new_ward_code: 1 }, { name: "idx_wm2025_new_ward" });
db.ward_mapping_2025.createIndex({ old_province_name: 1, old_district_name: 1, old_ward_name: 1 }, { name: "idx_wm2025_old_names" });
