from phone_intel import lookup


def test_nl_mobile():
    r = lookup("+31 6 12345678")
    assert r["valid"] and r["country"] == "NL" and r["type"] == "mobile"
    assert "+31612345678" in r["formats"] and "0612345678" in r["formats"] and "0031612345678" in r["formats"]
    assert r["timezones"] == ["Europe/Amsterdam"]
    assert r["search"]["whatsapp"] == "https://wa.me/31612345678"


def test_region_default():
    r = lookup("020 123 4567", region="NL")
    assert r["e164"] == "+31201234567" and r["type"] == "landline" and r["location"] == "Amsterdam"


def test_us_tollfree():
    assert lookup("+1 800 555 0199")["type"] == "toll-free"


def test_garbage():
    r = lookup("hello")
    assert r["valid"] is False and "error" in r
