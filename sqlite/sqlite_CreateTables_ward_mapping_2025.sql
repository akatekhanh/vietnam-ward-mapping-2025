-- DROP TABLE ward_mapping_2025_metadata;
-- DROP TABLE ward_mapping_2025;

-- CREATE ward_mapping_2025 TABLE: one row per (old ward, new ward) pair
CREATE TABLE ward_mapping_2025 (
	id INTEGER NOT NULL,
	old_ward_code TEXT NULL,
	old_ward_name TEXT NULL,
	old_ward_type TEXT NULL,
	old_district_code TEXT NOT NULL,
	old_district_name TEXT NOT NULL,
	old_district_type TEXT NOT NULL,
	old_province_code TEXT NOT NULL,
	old_province_name TEXT NOT NULL,
	old_province_type TEXT NOT NULL,
	new_ward_code TEXT NOT NULL,
	new_ward_name TEXT NOT NULL,
	new_ward_type TEXT NOT NULL,
	new_province_code TEXT NOT NULL,
	new_province_name TEXT NOT NULL,
	new_province_type TEXT NOT NULL,
	is_pre_2025 INTEGER NOT NULL,
	CONSTRAINT ward_mapping_2025_pre_2025_chk CHECK (is_pre_2025 IN (0, 1)),
	CONSTRAINT ward_mapping_2025_pkey PRIMARY KEY (id)
);

CREATE INDEX idx_wm2025_old_ward ON ward_mapping_2025(old_ward_code);
CREATE INDEX idx_wm2025_old_district ON ward_mapping_2025(old_district_code);
CREATE INDEX idx_wm2025_new_ward ON ward_mapping_2025(new_ward_code);
CREATE INDEX idx_wm2025_old_names ON ward_mapping_2025(old_province_name, old_district_name, old_ward_name);

-- CREATE ward_mapping_2025_metadata TABLE (single row: which release is installed)
CREATE TABLE ward_mapping_2025_metadata (
	dataset_version TEXT NOT NULL,
	released_at TEXT NOT NULL
);
