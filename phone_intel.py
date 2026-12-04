"""phone-intel: everything you can tell from a phone number offline, plus ready-made search links.

Country, region, line type (mobile / landline / voip / toll-free), original carrier,
timezone(s), every common written format (for searching), and dorks for search engines.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse

import phonenumbers
from phonenumbers import NumberParseException, PhoneNumberFormat as F, PhoneNumberType as T
from phonenumbers import carrier, geocoder, timezone

__version__ = "0.1.0"

TYPES = {T.MOBILE: "mobile", T.FIXED_LINE: "landline", T.FIXED_LINE_OR_MOBILE: "landline or mobile",
         T.VOIP: "voip", T.TOLL_FREE: "toll-free", T.PREMIUM_RATE: "premium rate", T.SHARED_COST: "shared cost",
         T.PERSONAL_NUMBER: "personal number", T.PAGER: "pager", T.UAN: "company number", T.VOICEMAIL: "voicemail"}


def variants(n: phonenumbers.PhoneNumber) -> list[str]:
    """The ways people actually write this number, for exact-match searching."""
    e164 = phonenumbers.format_number(n, F.E164)
    intl = phonenumbers.format_number(n, F.INTERNATIONAL)
    nat = phonenumbers.format_number(n, F.NATIONAL)
    digits_nat = "".join(c for c in nat if c.isdigit())
    out = [e164, intl, nat, digits_nat, e164.replace("+", "00"), intl.replace(" ", "-"), intl.replace(" ", ".")]
    seen, res = set(), []
    for v in out:
        if v not in seen:
            seen.add(v); res.append(v)
    return res


def lookup(raw: str, region: str | None = None) -> dict:
    try:
        n = phonenumbers.parse(raw, region)
    except NumberParseException as e:
        return {"input": raw, "valid": False, "error": str(e)}
    valid = phonenumbers.is_valid_number(n)
    r = {
        "input": raw,
        "valid": valid,
        "possible": phonenumbers.is_possible_number(n),
        "e164": phonenumbers.format_number(n, F.E164),
        "country": phonenumbers.region_code_for_number(n),
        "location": geocoder.description_for_number(n, "en") or None,
        "type": TYPES.get(phonenumbers.number_type(n), "unknown"),
        "carrier": carrier.name_for_number(n, "en") or None,
        "timezones": [z for z in timezone.time_zones_for_number(n) if z != "Etc/Unknown"],
        "formats": variants(n),
    }
    q = " OR ".join(f'"{v}"' for v in r["formats"][:4])
    r["search"] = {
        "google": "https://www.google.com/search?q=" + urllib.parse.quote(q),
        "bing": "https://www.bing.com/search?q=" + urllib.parse.quote(q),
        "duckduckgo": "https://duckduckgo.com/?q=" + urllib.parse.quote(q),
        "whatsapp": "https://wa.me/" + r["e164"].lstrip("+"),
        "telegram": "https://t.me/" + r["e164"],
    }
    return r


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="phone-intel", description="offline phone number intel")
    ap.add_argument("numbers", nargs="+")
    ap.add_argument("--region", help="default country for numbers without +code, e.g. NL")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = ap.parse_args(argv)
    res = [lookup(x, a.region) for x in a.numbers]
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False)); return 0
    for r in res:
        print(f"\n{r['input']}")
        if "error" in r:
            print(f"  can't parse: {r['error']}"); continue
        print(f"  valid       {'yes' if r['valid'] else 'no (possible: ' + ('yes' if r['possible'] else 'no') + ')'}")
        for k in ("e164", "country", "location", "type", "carrier"):
            if r.get(k):
                print(f"  {k:<12}{r[k]}")
        if r["timezones"]:
            print(f"  {'timezone':<12}{', '.join(r['timezones'])}")
        print(f"  {'formats':<12}{' · '.join(r['formats'])}")
        print(f"  {'search':<12}{r['search']['google']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
