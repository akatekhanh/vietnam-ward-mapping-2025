"""Pinned input data. Every file is kept in sources/ at the repository root,
so a build needs no network; a missing file is downloaded from its pinned URL."""

import csv
import json
import urllib.request
from pathlib import Path

from vnnames import clean

VAU = "https://raw.githubusercontent.com/tranngocminhhieu/vietnamadminunits/7fac8c45805aad9916b17237c54baf4502303b93"
TLQ = "https://raw.githubusercontent.com/thanglequoc/vietnamese-provinces-database/8b78ba5118715e1fa81769286724db79346abf52"
FILES = {
    "gso": f"{VAU}/data/raw/danhmuchanhchinh.gso.gov.vn_ward_2025-07-18.csv",
    "sapnhap": f"{VAU}/data/raw/sapnhap.bando.com.vn_ward_2025-07-17.csv",
    "convert": f"{VAU}/data/interim/convert_legacy_2025_simple.csv",
    "location": f"{VAU}/data/processed/legacy_63-province-10040-ward_with_location.csv",
    "units_now": f"{TLQ}/json/simplified_json_generated_data_vn_units.json",
    "alias": f"{VAU}/data/alias_keywords/legacy/alias_ward.csv",
}
DVHCVN = "https://raw.githubusercontent.com/daohoangson/dvhcvn/{}/data/dvhcvn.json"
SNAPSHOTS = [                                     # GSO list in force from, dvhcvn commit
    ("2023-04-10", "9ce1ab57a41bb056d6d3e77cbc9e2c561ff18ec5"),
    ("2024-02-01", "ed528e718ca50b0e469f18a6d6352a4b2f1102b2"),
    ("2024-05-01", "e503f1375e06e9ad375fd3696d01df07ce7e4f69"),
    ("2024-09-01", "f3d30bdd6f7eb69ad35d3ab4e6f138bd0a6cb8ef"),
    ("2024-11-01", "4426bca1996252d6556e968eb33c9546563eecb0"),
    ("2025-01-01", "87d3e0cce1f245216bbf00b0e5f2a07c99aa8aad"),
    ("2025-03-01", "eaddcea82fc336d59e908989f04178c336a9db10"),
]
SOURCES_DIR = Path(__file__).resolve().parent.parent / "sources"


def fetch(url, name):
    """Path of the pinned file `name` in sources/, downloading it if missing."""
    path = SOURCES_DIR / name
    if not path.exists():
        SOURCES_DIR.mkdir(exist_ok=True)
        print(f"  downloading {url}")
        urllib.request.urlretrieve(url, path)
    return path


def load(name):
    """A FILES entry: JSON for units_now, else a list of CSV rows."""
    path = fetch(FILES[name], FILES[name].rsplit("/", 1)[1])
    if name == "units_now":
        return json.loads(path.read_text(encoding="utf-8"))
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_snapshots():
    """[(date, {code: (ward, district, district code, province, province code)})]"""
    out = []
    for date, sha in SNAPSHOTS:
        path = fetch(DVHCVN.format(sha), f"dvhcvn_{date}_{sha[:8]}.json")
        wards = {}
        for p in json.loads(path.read_text(encoding="utf-8"))["data"]:
            for d in p["level2s"]:
                for w in d["level3s"]:
                    wards[int(w["level3_id"])] = (clean(w["name"]), clean(d["name"]), int(d["level2_id"]),
                                                  clean(p["name"]), int(p["level1_id"]))
        out.append((date, wards))
    return out
