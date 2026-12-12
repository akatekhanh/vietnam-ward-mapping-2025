-- DROP TABLE ward_mapping_2025_metadata;
-- DROP TABLE ward_mapping_2025;

-- CREATE ward_mapping_2025 TABLE: one row per (old ward, new ward) pair
CREATE TABLE ward_mapping_2025 (
	id NUMBER(10) NOT NULL,
	old_ward_code VARCHAR2(20 CHAR) NULL,
	old_ward_name VARCHAR2(100 CHAR) NULL,
	old_ward_type VARCHAR2(50 CHAR) NULL,
	old_district_code VARCHAR2(20 CHAR) NOT NULL,
	old_district_name VARCHAR2(100 CHAR) NOT NULL,
	old_district_type VARCHAR2(50 CHAR) NOT NULL,
	old_province_code VARCHAR2(20 CHAR) NOT NULL,
	old_province_name VARCHAR2(100 CHAR) NOT NULL,
	old_province_type VARCHAR2(50 CHAR) NOT NULL,
	new_ward_code VARCHAR2(20 CHAR) NOT NULL,
	new_ward_name VARCHAR2(100 CHAR) NOT NULL,
	new_ward_type VARCHAR2(50 CHAR) NOT NULL,
	new_province_code VARCHAR2(20 CHAR) NOT NULL,
	new_province_name VARCHAR2(100 CHAR) NOT NULL,
	new_province_type VARCHAR2(50 CHAR) NOT NULL,
	is_pre_2025 NUMBER(1) NOT NULL,
	CONSTRAINT ward_mapping_2025_pre_2025_chk CHECK (is_pre_2025 IN (0, 1)),
	CONSTRAINT ward_mapping_2025_pkey PRIMARY KEY (id)
);

CREATE INDEX idx_wm2025_old_ward ON ward_mapping_2025(old_ward_code);
CREATE INDEX idx_wm2025_old_district ON ward_mapping_2025(old_district_code);
CREATE INDEX idx_wm2025_new_ward ON ward_mapping_2025(new_ward_code);
CREATE INDEX idx_wm2025_old_names ON ward_mapping_2025(old_province_name, old_district_name, old_ward_name);

-- CREATE ward_mapping_2025_metadata TABLE (single row: which release is installed)
CREATE TABLE ward_mapping_2025_metadata (
	dataset_version VARCHAR2(50 CHAR) NOT NULL,
	released_at DATE NOT NULL
);
