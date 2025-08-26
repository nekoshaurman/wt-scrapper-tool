import re
import unicodedata

# wt markers
_MARKER_PREFIXES = set("▄␗▀▂◄◔◊▅▃◌◘◐␠○◗⋠␙◡◢")

_UNICODE_SPACES = re.compile(r"[\u00A0\u1680\u180E\u2000-\u200A\u202F\u205F\u3000\uFEFF]")

_ZERO_WIDTH_AND_CONTROL = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2060\u2066-\u2069]")

# private Use Area
_PUA = re.compile(r"[\uE000-\uF8FF]")


def clean_unit_name(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)

    # delete prefix
    i = 0
    while i < len(s) and s[i] in _MARKER_PREFIXES:
        i += 1
    s = s[i:].lstrip(" \t.-–—·")

    # normal space
    s = _UNICODE_SPACES.sub(" ", s)

    s = _ZERO_WIDTH_AND_CONTROL.sub("", s)
    s = _PUA.sub("", s)

    # strip result
    s = re.sub(r"[ \t]{2,}", " ", s).strip()

    return s
