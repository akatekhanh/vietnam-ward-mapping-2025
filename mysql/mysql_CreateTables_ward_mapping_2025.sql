-- DROP TABLE ward_mapping_2025_metadata;
-- DROP TABLE ward_mapping_2025;

-- CREATE ward_mapping_2025 TABLE: one row per (old ward, new ward) pair
CREATE TABLE ward_mapping_2025 (
	id integer NOT NULL,
	old_ward_code varchar(20) NULL,
	old_ward_name varchar(100) NULL,
	old_ward_type varchar(50) NULL,
	old_district_code varchar(20) NOT NULL,
	old_district_name varchar(100) NOT NULL,
	old_district_type varchar(50) NOT NULL,
	old_province_code varchar(20) NOT NULL,
	old_province_name varchar(100) NOT NULL,
	old_province_type varchar(50) NOT NULL,
	new_ward_code varchar(20) NOT NULL,
	new_ward_name varchar(100) NOT NULL,
	new_ward_type varchar(50) NOT NULL,
	new_province_code varchar(20) NOT NULL,
	new_province_name varchar(100) NOT NULL,
	new_province_type varchar(50) NOT NULL,
	is_pre_2025 boolean NOT NULL,
	CONSTRAINT ward_mapping_2025_pkey PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE INDEX idx_wm2025_old_ward ON ward_mapping_2025(old_ward_code);
CREATE INDEX idx_wm2025_old_district ON ward_mapping_2025(old_district_code);
CREATE INDEX idx_wm2025_new_ward ON ward_mapping_2025(new_ward_code);
CREATE INDEX idx_wm2025_old_names ON ward_mapping_2025(old_province_name, old_district_name, old_ward_name);

-- CREATE ward_mapping_2025_metadata TABLE (single row: which release is installed)
CREATE TABLE ward_mapping_2025_metadata (
	dataset_version varchar(50) NOT NULL,
	released_at date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
