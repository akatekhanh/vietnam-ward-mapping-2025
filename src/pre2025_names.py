"""
Ward names in use before the 1 July 2025 list: the 2023-2025 mergers.

The main mapping starts from GSO's list of 18 July 2025, which already has the
mergers of 2024 and early 2025 (Phường 9, Quận 8 joined Phường Hưng Phú on
1 Jan 2025). This module finds every ward name GSO listed from April 2023 on
that the July 2025 list no longer has, and the July 2025 ward(s) now covering
it, so older addresses still match. Old names that are still in the July 2025
list are not repeated: a ward that only lost part of its area keeps its row.

Each name is followed to the July 2025 list by:
  code       its GSO code is still there (renamed, retyped, moved to another
             district, or it was the ward whose code the merged ward kept);
  alias      vietnamadminunits' table of merged ward names, limited to the
             districts the old district's wards went to;
  same name  a ward with the same name in those districts (the merged ward
             kept this name but another ward's code);
  OVERRIDES  checked by hand against the resolution text.
A ward split between wards gets all of them. Codes in neither the April 2023
nor the July 2025 list are skipped: they are wards merged away before 2023
(Xã Tư Nghĩa, Cát Tiên, Lâm Đồng, still listed in 2019) that GSO's lists of
early 2025 showed again by mistake.

Sources (pinned commits): dvhcvn (GPL-3.0), GSO ward lists by date;
vietnamadminunits (MIT), data/alias_keywords/legacy/alias_ward.csv.
"""

import re
from collections import defaultdict

from sources import load, load_snapshots
from vnnames import DISTRICT_TYPES, PROVINCE_TYPES, WARD_TYPES, flat, nkey, split_type

# (province, district, ward) as GSO listed it -> [(district, ward) in July 2025],
# added to whatever the rules above find. Each is checked against the
# resolution text kept in refs/2023-2025/.
OVERRIDES = {
    # hai-duong-cap-xa.md, Điều 1 khoản 6a (1 Dec 2024): "...toàn bộ ... của xã
    # Phúc Thành để nhập vào thị trấn Phú Thái" (GSO spells it 'Phúc Thành A')
    ("Hải Dương", "Kim Thành", "Phúc Thành A"): [("Kim Thành", "Phú Thái")],
    # 1251-da-nang-cap-huyen-cap-xa.md: phường Hải Châu formed from the whole of
    # phường Hải Châu I and phường Hải Châu II
    ("Đà Nẵng", "Hải Châu", "Hải Châu II"): [("Hải Châu", "Hải Châu")],
    # 1237-ben-tre-cap-xa.md (1 Dec 2024): "Nhập toàn bộ ... của xã Phú An Hòa
    # ... vào xã An Phước"
    ("Bến Tre", "Châu Thành", "Phú An Hòa"): [("Châu Thành", "An Phước")],
    # 1278-ho-chi-minh-cap-xa.md (1 Jan 2025) splits these two; the alias table
    # has one side. Bình Thạnh b), c): part of Phường 6 to Phường 5, the rest to
    # Phường 7. Gò Vấp c), d): part of Phường 13 to Phường 14, the rest to Phường 15.
    ("Hồ Chí Minh", "Bình Thạnh", "6"): [("Bình Thạnh", "5"), ("Bình Thạnh", "7")],
    ("Hồ Chí Minh", "Gò Vấp", "13"): [("Gò Vấp", "14"), ("Gò Vấp", "15")],
}


def akey(s):
    """Key of the alias table: no diacritics or spaces, no leading zeros."""
    return re.sub(r"(?<=\D)0+(?=\d)", "", flat(s))


def place_key(wtype, name, dtype, district, province):
    return (wtype, nkey(name), dtype, nkey(district), nkey(province))


def load_aliases(old, review):
    """(province code, alias key) -> July 2025 ward codes."""
    where = {}
    for c, o in old.items():
        where[(akey(o["ptype"] + " " + o["province"]), akey(o["dtype"] + " " + o["district"]),
               akey(o["type"] + " " + o["name"]))] = c
    aliases = defaultdict(set)
    for r in load("alias"):
        c = where.get((akey(r["province_key"]), akey(r["district_key"]), akey(r["ward_key"])))
        if c is None:
            review["alias table row whose ward is not in the July 2025 list (ignored)"].append(
                f"{r['province_key']}/{r['district_key']}/{r['ward_key']} <- {r['alias_keyword']}")
            continue
        aliases[(old[c]["pcode"], akey(r["alias_keyword"]))].add(c)
    return aliases


def successor(c, name, wtype, pcode, districts, old, aliases, by_flat):
    """July 2025 ward codes now covering old ward `c`, how they were found, and
    whether code and alias table disagree. `districts`: where its district went."""
    by_code = {c} if c in old else set()
    keys = [akey(wtype + " " + name)] + ([akey(name)] if not name.isdigit() else [])
    by_alias = {t for k in keys for t in aliases.get((pcode, k), ()) if old[t]["dcode"] in districts}
    if by_code or by_alias:
        how = "code and alias" if by_code and by_alias else "code" if by_code else "alias"
        return by_code | by_alias, how, bool(by_code and by_alias and not by_code <= by_alias)
    same = {t for t in by_flat.get((pcode, flat(name)), ()) if old[t]["dcode"] in districts}
    return same, "same name", False


def pre2025_names(old, review):
    """[(old-name fields, July 2025 ward codes, sort key)] for every ward name
    GSO listed from April 2023 on that the July 2025 list no longer has."""
    current = {place_key(o["type"], o["name"], o["dtype"], o["district"], o["province"]) for o in old.values()}
    by_name = {(o["pcode"], nkey(o["district"]), nkey(o["name"])): c for c, o in old.items()}
    by_flat, in_province = defaultdict(set), defaultdict(set)
    for c, o in old.items():
        by_flat[(o["pcode"], flat(o["name"]))].add(c)
        in_province[o["pcode"]].add(o["dcode"])
    overrides = {tuple(map(nkey, k)): v for k, v in OVERRIDES.items()}
    aliases = load_aliases(old, review)
    snapshots = load_snapshots()
    first = snapshots[0][1]
    found, skipped = {}, set()
    for date, wards in snapshots:
        successors = defaultdict(set)             # district code then -> its districts in July 2025
        for c, w in wards.items():
            if c in old:
                successors[w[2]].add(old[c]["dcode"])
        for c, (wfull, dfull, dcode, pfull, pcode) in wards.items():
            name, wtype = split_type(wfull, WARD_TYPES)
            district, dtype = split_type(dfull, DISTRICT_TYPES)
            province, ptype = split_type(pfull, PROVINCE_TYPES)
            key = place_key(wtype, name, dtype, district, province)
            if key in current:
                continue
            if c not in first and c not in old:
                skipped.add(f"{wfull}, {dfull}, {pfull} (code {c})")
                continue
            e = found.setdefault(key, {"targets": set(), "how": set(), "codes": set()})
            e["fields"] = {"old_ward_code": c, "old_ward_name": name, "old_ward_type": wtype,
                           "old_district_code": dcode, "old_district_name": district, "old_district_type": dtype,
                           "old_province_code": pcode, "old_province_name": province, "old_province_type": ptype,
                           "is_pre_2025": True}
            e["sort"] = (pcode, dcode, c)
            e["last"] = date
            if c in e["codes"]:
                continue
            e["codes"].add(c)
            targets, how, disagree = successor(c, name, wtype, pcode, successors[dcode] or in_province[pcode],
                                               old, aliases, by_flat)
            hand = {by_name[(pcode, nkey(d), nkey(w))]
                    for d, w in overrides.get((nkey(province), nkey(district), nkey(name)), ())}
            if not hand <= targets:
                how = "checked by hand" if not targets else how + " + checked by hand"
            e["targets"] |= targets | hand
            e["how"].add(how)
            if disagree:
                review["pre-2025 name: GSO code and alias table point to different wards (both kept)"].append(
                    f"{wfull}, {dfull}, {pfull}")

    def show(c):
        return f"{old[c]['type']} {old[c]['name']} ({old[c]['dtype']} {old[c]['district']})"
    out = []
    for e in found.values():
        f = e["fields"]
        label = f"{f['old_ward_type']} {f['old_ward_name']}, {f['old_district_type']} {f['old_district_name']}, " \
                f"{f['old_province_type']} {f['old_province_name']} (last listed {e['last']})"
        if not e["targets"]:
            review["PROBLEM: pre-2025 name with no July 2025 ward found"].append(label)
            continue
        how = " + ".join(sorted(e["how"]))
        review[f"pre-2025 names added, found by {how}"].append(
            f"{label} -> {'; '.join(sorted(map(show, e['targets'])))}")
        if len(e["targets"]) > 1:
            review["pre-2025 name split between July 2025 wards (all kept)"].append(
                f"{label} -> {'; '.join(sorted(map(show, e['targets'])))}")
        out.append((f, e["targets"], e["sort"]))
    review["pre-2025 code skipped: ward merged before April 2023, shown again only in GSO's early-2025 lists"] += sorted(skipped)
    return sorted(out, key=lambda x: x[2])
