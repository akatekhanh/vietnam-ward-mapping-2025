"""Vietnamese administrative unit names: type prefixes and matching keys."""

import re
import unicodedata

WARD_TYPES = ("Thị trấn", "Phường", "Xã", "Đặc khu")
DISTRICT_TYPES = ("Thành phố", "Thị xã", "Quận", "Huyện")
PROVINCE_TYPES = ("Thủ đô", "Thành phố", "Tỉnh")
TONES = "̣̀́̃̉"
ROMAN = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5"}


def nfc(s):
    return unicodedata.normalize("NFC", s or "").strip()


def nkey(s):
    """Exact-ish key: ignores case, apostrophes, hyphens, dots and old/new tone
    placement ('Hoà' == 'Hòa'), but tones still count ('Giang' != 'Giàng')."""
    s = unicodedata.normalize("NFD", nfc(s).lower())
    s = re.sub(rf"([ou])([{TONES}])([aey])(?![a-z])", r"\1\3\2", s)
    s = re.sub(r"[’‘`'ʼ]", "", unicodedata.normalize("NFC", s))
    return re.sub(r"\s+", " ", re.sub(r"[-.]", " ", s)).strip()


def flat(s):
    """No diacritics or spaces, đ = d, roman = arabic numerals, 'NT' = 'Nông trường':
    'Đăk Long' ~ 'Đắk Long', 'EaBar' ~ 'Ea Bar', 'Phường IV' ~ 'Phường 4'."""
    s = re.sub(r"^n ?t ", "nông trường ", nkey(s))
    s = " ".join(ROMAN.get(w, w) for w in s.split())
    return "".join(c for c in unicodedata.normalize("NFD", s.replace("đ", "d")) if c.isascii() and c != " ")


def loose(s):
    """flat() plus common consonant variants: ch/tr, x/s, y/i, r/d, k/c."""
    s = flat(s)
    for a, b in (("ch", "tr"), ("x", "s"), ("y", "i"), ("r", "d"), ("k", "c")):
        s = s.replace(a, b)
    return s


def split_type(full, types, required=True):
    """'Thị Trấn Ái Tử' -> ('Ái Tử', 'Thị trấn'). Prefix match ignores case."""
    s = nfc(full)
    for t in types:
        if s.lower().startswith(t.lower() + " "):
            return s[len(t) + 1:].strip(), t
    if required:
        raise ValueError(f"no type prefix in {full!r}")
    return s, None


def clean(s):
    """'Phường Hải Châu  I' -> 'Phường Hải Châu I'; 'Phường 01' -> 'Phường 1'."""
    return re.sub(r"\b0+(?=\d)", "", re.sub(r"\s+", " ", nfc(s)))
