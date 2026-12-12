#!/usr/bin/env python3
"""
Build the old -> new ward mapping for Vietnam's 1 July 2025 reform:
  63 provinces, province-district-ward  ->  34 provinces, province-ward.

One row per (old ward, new ward) pair: an old ward split across several new
wards appears once per new ward. The 5 island districts that had no wards
(Bạch Long Vĩ, Cồn Cỏ, Hoàng Sa, Lý Sơn, Côn Đảo) appear with an empty old ward.
Ward names GSO listed from April 2023 but merged away before July 2025 (Phường 9,
Quận 8 joined Phường Hưng Phú on 1 Jan 2025) get rows too, flagged is_pre_2025:
see pre2025_names.py.

How a pair is decided: each new ward's official "formed from" text
(sapnhap.bando.com.vn, from resolutions 1654-1687/NQ-UBTVQH15) is matched to the
official list of old wards (GSO, 18 July 2025). A name shared by several old
wards is resolved by, in order: the district the text names, the district of
the new ward's other predecessors, distance. Old wards the text never names
fall back to the vietnamadminunits converter. Every inferred decision is
written to the review file.

Writes csv/ward_mapping_2025.csv and json/ward_mapping_2025.json (names and
GSO codes), csv/ward_mapping_2025_compat.csv (13 columns, names only), the
import scripts in postgresql/, mysql/, sqlserver/, oracle/, sqlite/ and
mongodb/ (see export_db.py), and docs/ward_mapping_2025_review.txt.
Reads the pinned files in sources/.

Usage: python3 src/build_ward_mapping_2025.py [reference.csv]
  reference.csv: optional mapping in the compat format to compare with, for
  the old districts it covers.
"""

import difflib
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))    # importable under python -I too

import export                                                # noqa: E402
import export_db                                             # noqa: E402
from pre2025_names import pre2025_names                      # noqa: E402
from sources import load                                     # noqa: E402
from vnnames import (DISTRICT_TYPES, PROVINCE_TYPES, WARD_TYPES,  # noqa: E402
                     loose, nfc, nkey, split_type)

ROOT = Path(__file__).resolve().parent.parent

NON_UNIT = re.compile(r"^(khu vực|trường bắn)", re.I)  # areas, not wards: 'Trường bắn TB1'


def split_top_level(text):
    parts, depth, cur = [], 0, []
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    return [p.strip() for p in parts if p.strip()]


def parse_item(item):
    """One predecessor in the official text ->
    {type, name, district hint, province hint, whole district?}.
    'Thị trấn Châu Thành (huyện Châu Thành, tỉnh Trà Vinh)' -> type 'Thị trấn',
    name 'Châu Thành', district 'Châu Thành', province 'Trà Vinh'.
    'Huyện Kiên Hải' -> the whole district."""
    district = province = None
    for h in re.findall(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)", item):
        for part in h.split(","):
            part = re.sub(r"^thuộc\s+", "", nfc(part), flags=re.I)
            name, t = split_type(part, DISTRICT_TYPES, required=False)
            if t:
                district = name
            name, t = split_type(part, ("Tỉnh",), required=False)
            if t:
                province = name
    s = re.sub(r"\([^()]*(\([^()]*\)[^()]*)*\)", " ", nfc(item)).strip()
    s = re.sub(r"^(một phần|phần còn lại)( (diện tích|của))*\s+", "", s, flags=re.I)
    dname, dtype = split_type(s, DISTRICT_TYPES, required=False)
    if dtype:
        return {"type": None, "name": dname, "district": dname, "province": province, "whole_district": True}
    name, wtype = split_type(s, WARD_TYPES, required=False)
    return {"type": wtype, "name": nfc(name), "district": district, "province": province,
            "whole_district": False}


def same_place(a, b):
    return nkey(a) == nkey(b) or loose(a) == loose(b)


def km(a, b):
    if None in (a, b):
        return math.inf
    (la1, lo1), (la2, lo2) = a, b
    x = math.radians(lo2 - lo1) * math.cos(math.radians((la1 + la2) / 2))
    return 6371 * math.hypot(x, math.radians(la2 - la1))


def num(s):
    try:
        return float(str(s).replace(",", "."))
    except ValueError:
        return None


def load_old(gso, location, review):
    """Old wards by GSO code. Type comes from the name prefix: the GSO 'Cấp'
    column is wrong for a few units (Phường 5 and 15, Quận Phú Nhuận = 'Xã')."""
    loc = {int(float(r["wardCode"])): (num(r["wardLat"]), num(r["wardLon"]))
           for r in location if r["wardCode"] and r["wardLat"]}
    old = {}
    for r in gso:
        ward, wtype = split_type(r["Tên"], WARD_TYPES)
        district, dtype = split_type(r["Quận Huyện"], DISTRICT_TYPES)
        province, ptype = split_type(r["Tỉnh / Thành Phố"], PROVINCE_TYPES)
        if wtype != r["Cấp"]:
            review["old ward type fixed (GSO 'Cấp' contradicts the name)"].append(
                f"{r['Tên']}, {r['Quận Huyện']}, {r['Tỉnh / Thành Phố']}: GSO {r['Cấp']} -> {wtype}")
        code = int(r["Mã"])
        old[code] = {"name": ward, "type": wtype, "district": district, "dtype": dtype,
                     "dcode": int(r["Mã QH"]), "province": province, "ptype": ptype,
                     "pcode": int(r["Mã TP"]), "loc": loc.get(code)}
    return old


def load_new(convert, units_now, review):
    """New wards by official code. Name spelling from the July 2025 list (as in
    the resolutions); type from the current list, since 22 communes in Bắc Ninh
    and Đồng Nai became wards after 1 July 2025."""
    type_now = {int(w["Code"]): split_type(w["FullName"], WARD_TYPES)[1]
                for p in units_now for w in p["Wards"]}
    new, province_of_old = {}, {}
    for r in convert:
        code = int(r["newWardCode"])
        name, wtype = split_type(r["newWard"], WARD_TYPES)
        pname, ptype = split_type(r["newProvince"], PROVINCE_TYPES)
        if code not in new:
            now = type_now[code]
            if now != wtype:
                review["new ward type changed after 1 Jul 2025 (current type used)"].append(
                    f"{r['newWard']}, {r['newProvince']}: {wtype} -> {now}")
            new[code] = {"name": name, "type": now, "province": pname, "ptype": ptype,
                         "pcode": int(r["newProvinceCode"])}
        old_p = int(r["provinceCode"])
        if province_of_old.setdefault(old_p, int(r["newProvinceCode"])) != int(r["newProvinceCode"]):
            raise ValueError(f"old province {old_p} maps to two new provinces")
    return new, province_of_old


def describe(o):
    return f"{o['type']} {o['name']} ({o['dtype']} {o['district']}, {o['province']})"


def candidates(it, wards, old):
    """Old wards in the new province that the item may name: (exact, wide).
    exact = same name up to case and tone placement; wide adds spelling
    variants ('Văn Tự' ~ 'Vân Từ', 'Mỵ Hòa' ~ 'Mi Hòa'). Hints narrow both."""
    if it["whole_district"]:
        c = [c for c in wards if same_place(old[c]["district"], it["name"])]
        return c, c
    def names(c):                                 # 'Phường Đúc' is also called 'Đúc'
        n = old[c]["name"]
        return n, split_type(n, WARD_TYPES, required=False)[0]
    exact = [c for c in wards if nkey(it["name"]) in map(nkey, names(c))]
    wide = [c for c in wards if c in exact or loose(it["name"]) in map(loose, names(c))]

    def hinted(cands, strict):
        """Keep candidates in the named district/province. If none is, the
        exact list becomes empty ('Ea Bar (huyện Sông Hinh)' is spelled 'EaBar'
        there) while the wide list keeps all, in case the hint is misspelled."""
        for field in ("province", "district"):
            if it[field]:
                hit = [c for c in cands if same_place(old[c][field], it[field])]
                cands = hit if hit or strict else cands
        return cands
    return hinted(exact, True), hinted(wide, False)


def resolve(old, new, province_of_old, sapnhap, review):
    """Returns {(old_code, new_code)} decided from the official text.
    Pass 1: an item with exactly one exact-name candidate of the stated type
            is certain, and claims that old ward.
    Pass 2: other items rank their candidates by: same district as the new
            ward's certain predecessors, not claimed in pass 1, ward type named
            in the text, distance to the new ward, exact spelling.
            'Không sáp nhập' (unchanged) entries always go here.
    Pass 3: names matching nothing are compared, by spelling similarity, only
            with old wards no new ward has claimed."""
    pool = defaultdict(list)                      # new province code -> old codes
    for c, o in old.items():
        pool[province_of_old[o["pcode"]]].append(c)
    new_by_name = defaultdict(list)               # (new province, name key) -> new codes
    for c, n in new.items():
        new_by_name[(n["pcode"], nkey(n["name"]))].append(c)
    province_code = {nkey(n["province"]): n["pcode"] for n in new.values()}

    pairs, leftovers, entries = set(), defaultdict(list), []
    for s in sapnhap:
        pcode = province_code[nkey(split_type(s["tentinh"], PROVINCE_TYPES)[0])]
        label = f"{s['loai']} {nfc(s['tenhc'])}, {nfc(s['tentinh'])}"
        codes = new_by_name[(pcode, nkey(s["tenhc"]))]
        if len(codes) != 1:
            codes = [c for c in codes if new[c]["type"].lower() == s["loai"].lower()]
        if len(codes) != 1:
            review["PROBLEM: new ward in official text not found in code list"].append(label)
            continue
        new_code, here = codes[0], (num(s["vido"]), num(s["kinhdo"]))
        text = nfc(s["truocsapnhap"])
        unchanged = nkey(text).startswith("không sáp nhập")
        if unchanged:
            items = [dict(parse_item(nfc(s["tenhc"])), raw=text)]
        else:
            items = [dict(parse_item(i), raw=i) for i in split_top_level(text) if not NON_UNIT.match(i)]
        for it in items:
            exact, wide = candidates(it, pool[pcode], old)
            if it["whole_district"]:                  # an island district without wards matches nothing
                pairs.update((c, new_code) for c in wide)
            elif wide:
                entries.append({"label": label, "new": new_code, "here": here, "it": it,
                                "exact": exact, "wide": wide, "unchanged": unchanged})
            else:
                leftovers[pcode].append((label, new_code, here, it))

    sure = defaultdict(Counter)                   # new ward -> districts of certain predecessors
    claimed = set()
    for e in entries:                             # pass 1
        ex, t = e["exact"], e["it"]["type"]
        if not e["unchanged"] and len(ex) == 1 and t in (None, old[ex[0]]["type"]):
            pairs.add((ex[0], e["new"]))
            claimed.add(ex[0])
            sure[e["new"]][old[ex[0]]["dcode"]] += 1
            e["done"] = True
    for e in entries:                             # pass 2
        if e.get("done"):
            continue
        it, here, s = e["it"], e["here"], sure[e["new"]]
        rank = lambda c: (-s[old[c]["dcode"]], c in claimed, it["type"] not in (None, old[c]["type"]),
                          km(old[c]["loc"], here), nkey(old[c]["name"]) != nkey(it["name"]))
        ranked = sorted(e["wide"], key=rank)
        if len(ranked) > 1:
            a, b = rank(ranked[0]), rank(ranked[1])
            how = next(h for i, h in enumerate(("same district as the other predecessors",
                                                "the other candidate is named elsewhere",
                                                "ward type named in the text", "nearest to the new ward",
                                                "exact spelling")) if a[i] != b[i] or i == 4)
            review[f"same or similar names resolved by {how}"].append(
                f"{e['label']}: '{it['raw']}' -> {describe(old[ranked[0]])}; not "
                + "; ".join(describe(old[c]) for c in ranked[1:]))
        elif nkey(old[ranked[0]]["name"]) != nkey(it["name"]) or \
                it["type"] not in (None, old[ranked[0]]["type"]):
            review["name or type spelled differently in official text"].append(
                f"{e['label']}: '{it['raw']}' -> {describe(old[ranked[0]])}")
        pairs.add((ranked[0], e["new"]))

    claimed = {c for c, _ in pairs}
    for pcode, items in leftovers.items():
        for label, new_code, here, it in items:
            free = [c for c in pool[pcode] if c not in claimed]
            scored = sorted(((difflib.SequenceMatcher(None, loose(it["name"]), loose(old[c]["name"])).ratio(),
                              -km(old[c]["loc"], here), c) for c in free), reverse=True)
            if scored and scored[0][0] >= 0.6:
                c = scored[0][2]
                pairs.add((c, new_code))
                claimed.add(c)
                review["name spelled differently in official text, matched to an unclaimed old ward"].append(
                    f"{label}: '{it['raw']}' -> {describe(old[c])}")
            else:
                review["official text names a ward that matches no unclaimed old ward"].append(
                    f"{label}: '{it['raw']}'")
    return pairs


def add_converter_fallback(pairs, old, new, convert, review):
    """Old wards the official text never names take the converter's answer.
    Also records where the result differs from the converter. Returns the
    converter's island-district rows (no ward code) and old -> new wards."""
    converter, islands = defaultdict(set), []
    for r in convert:
        if r["wardCode"]:
            converter[int(float(r["wardCode"]))].add(int(r["newWardCode"]))
        else:
            islands.append(r)
    ours = defaultdict(set)
    for o, n in pairs:
        ours[o].add(n)

    def names(codes):
        return ", ".join(sorted(f"{new[n]['type']} {new[n]['name']}" for n in codes))
    for c in sorted(set(old) - set(ours)):
        pairs.update((c, n) for n in converter[c])
        ours[c] |= converter[c]
        review["old ward not named in official text (converter used)"].append(
            f"{describe(old[c])} -> {names(converter[c])}")
    for c in sorted(ours):
        if ours[c] != converter[c]:
            review["differs from vietnamadminunits converter (this output follows the official text)"].append(
                f"{describe(old[c])}: here [{names(ours[c])}], converter [{names(converter[c])}]")
    return islands, ours


def main():
    review = defaultdict(list)
    old = load_old(load("gso"), load("location"), review)
    convert = load("convert")
    new, province_of_old = load_new(convert, load("units_now"), review)
    pairs = resolve(old, new, province_of_old, load("sapnhap"), review)
    islands, ours = add_converter_fallback(pairs, old, new, convert, review)
    earlier = [(f, set().union(*(ours[t] for t in targets)), s) for f, targets, s in pre2025_names(old, review)]
    rows = export.build_rows(pairs, islands, earlier, old, new)
    for folder in ("csv", "json", "docs"):
        (ROOT / folder).mkdir(exist_ok=True)
    export.write_public_csv(rows, ROOT / "csv" / "ward_mapping_2025.csv")
    export.write_json(rows, ROOT / "json" / "ward_mapping_2025.json")
    export.write_compat_csv(rows, ROOT / "csv" / "ward_mapping_2025_compat.csv")
    export_db.write_all(export.public_records(rows), ROOT)

    new_covered = {n for _, n in pairs} | {int(r["newWardCode"]) for r in islands}
    lines = [f"rows: {len(rows)}",
             f"old wards covered: {len({c for c, _ in pairs})} of {len(old)}, plus {len(islands)} island districts",
             f"new wards covered: {len(new_covered)} of {len(new)}, "
             f"provinces: {len({w['pcode'] for w in new.values()})}",
             f"old wards split across several new wards: {sum(len(s) > 1 for s in ours.values())}",
             f"pre-2025 names added: {len(earlier)}, rows {sum(r['is_pre_2025'] for r in rows)}"]
    if len(sys.argv) > 1:
        only_ref, only_here = export.compare_with_reference([r for r in rows if not r["is_pre_2025"]], sys.argv[1])
        lines.append(f"vs reference: {len(only_ref)} pairs only in reference, {len(only_here)} only here")
        review["reference pairs missing here"] += [str(p) for p in only_ref]
        review["pairs here missing from reference"] += [str(p) for p in only_here]
    export.write_review(lines, review, ROOT / "docs" / "ward_mapping_2025_review.txt")
    print(f"wrote outputs under {ROOT}")


if __name__ == "__main__":
    main()
