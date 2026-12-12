"""Output files: the public CSV and JSON, the 13-column compat CSV, the review."""

import csv
import json
import os
import time

from vnnames import DISTRICT_TYPES, PROVINCE_TYPES, nkey, split_type

PUBLIC_COLUMNS = [
    "old_ward_code", "old_ward_name", "old_ward_type",
    "old_district_code", "old_district_name", "old_district_type",
    "old_province_code", "old_province_name", "old_province_type",
    "new_ward_code", "new_ward_name", "new_ward_type",
    "new_province_code", "new_province_name", "new_province_type",
    "is_pre_2025",
]
COMPAT_COLUMNS = [
    "old_ward_name", "old_ward_type", "old_district_name", "old_district_type",
    "old_province_name", "old_province_type", "new_ward_name", "new_ward_type",
    "new_district_name", "new_district_type", "new_province_name", "new_province_type",
    "ingestion_timestamp",
]
CODE_WIDTH = {"old_ward_code": 5, "old_district_code": 3, "old_province_code": 2,
              "new_ward_code": 5, "new_province_code": 2}


def build_rows(pairs, islands, earlier, old, new):
    """One dict per (old ward, new ward) pair, sorted by new province, new ward,
    old ward. `earlier`: [(old-name fields, new ward codes, sort key)] for
    pre-2025 names, whose fields already carry their codes and is_pre_2025."""
    def row(old_part, n, sort_tail):
        w = new[n]
        return {**old_part, "new_ward_code": n, "new_ward_name": w["name"], "new_ward_type": w["type"],
                "new_province_code": w["pcode"], "new_province_name": w["province"],
                "new_province_type": w["ptype"], "_sort": (w["pcode"], n) + sort_tail}

    def old_part(code, name, wtype, dcode, district, dtype, pcode, province, ptype):
        return {"old_ward_code": code, "old_ward_name": name, "old_ward_type": wtype,
                "old_district_code": dcode, "old_district_name": district, "old_district_type": dtype,
                "old_province_code": pcode, "old_province_name": province, "old_province_type": ptype,
                "is_pre_2025": False}
    rows = []
    for c, n in pairs:
        o = old[c]
        rows.append(row(old_part(c, o["name"], o["type"], o["dcode"], o["district"], o["dtype"],
                                 o["pcode"], o["province"], o["ptype"]),
                        n, (o["pcode"], o["dcode"], c)))
    for r in islands:                             # island districts without wards
        district, dtype = split_type(r["district"], DISTRICT_TYPES)
        province, ptype = split_type(r["province"], PROVINCE_TYPES)
        dcode, pcode = int(r["districtCode"]), int(r["provinceCode"])
        rows.append(row(old_part(None, None, None, dcode, district, dtype, pcode, province, ptype),
                        int(r["newWardCode"]), (pcode, dcode, 0)))
    for fields, news, sort_tail in earlier:
        rows += [row(fields, n, sort_tail) for n in news]
    return sorted(rows, key=lambda r: r["_sort"])


def value(column, v):
    """Codes zero-padded as GSO writes them ('00001'); None stays None."""
    if v is None or isinstance(v, bool):
        return v
    return str(v).zfill(CODE_WIDTH[column]) if column in CODE_WIDTH else str(v)


def write_public_csv(rows, path):
    """UTF-8 with BOM (Excel reads Vietnamese correctly), LF, minimal quoting."""
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(PUBLIC_COLUMNS)
        for r in rows:
            vals = (value(c, r[c]) for c in PUBLIC_COLUMNS)
            w.writerow("" if v is None else str(v).lower() if isinstance(v, bool) else v for v in vals)


def public_records(rows):
    """Rows as published: PUBLIC_COLUMNS only, codes as zero-padded strings,
    empty cells None, is_pre_2025 a bool."""
    return [{c: value(c, r[c]) for c in PUBLIC_COLUMNS} for r in rows]


def write_json(rows, path):
    """A JSON array with one object per line: codes as strings, flag as bool."""
    records = (json.dumps(r, ensure_ascii=False) for r in public_records(rows))
    with open(path, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(records) + "\n]\n")


def write_compat_csv(rows, path):
    """Names only, 13 columns: UTF-8 with BOM, LF, every value quoted, NULL as
    an empty field, new district always NULL. ingestion_timestamp is the build
    time, or SOURCE_DATE_EPOCH when set (for reproducible files)."""
    stamp = os.environ.get("SOURCE_DATE_EPOCH") or str(int(time.time()))

    def q(v):
        return "" if v is None else '"' + str(v).replace('"', '""') + '"'
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(",".join(q(c) for c in COMPAT_COLUMNS) + "\n")
        for r in rows:
            r = {**r, "new_district_name": None, "new_district_type": None, "ingestion_timestamp": stamp}
            f.write(",".join(q(r[c]) for c in COMPAT_COLUMNS) + "\n")


def write_review(lines, review, path):
    lines = lines + [f"{k}: {len(v)}" for k, v in sorted(review.items())]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
        for k, v in sorted(review.items()):
            f.write(f"\n## {k} ({len(v)})\n" + "".join(f"- {x}\n" for x in v))
    print("\n".join(lines))


def compare_with_reference(rows, path):
    """Pairs that differ from a reference mapping in the compat format, for the
    old districts it covers: (only in reference, only here)."""
    def pair(r):
        return (nkey(r["old_district_type"]), nkey(r["old_district_name"]), nkey(r["old_ward_name"] or ""),
                nkey(r["new_ward_type"]), nkey(r["new_ward_name"]))
    with open(path, encoding="utf-8-sig", newline="") as f:
        reference = list(csv.DictReader(f))
    provinces = {r["old_province_name"] for r in reference}
    districts = {(nkey(r["old_district_type"]), nkey(r["old_district_name"])) for r in reference}
    ours = {pair(r) for r in rows if r["old_province_name"] in provinces and pair(r)[:2] in districts}
    theirs = {pair(r) for r in reference}
    return sorted(theirs - ours), sorted(ours - theirs)
