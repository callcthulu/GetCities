"""Parse country, postal code and city without contacting a geocoder."""
import re

import pycountry


def _country_index(countries):
    codes = {}
    names = []
    alpha2 = set()
    for country in countries:
        code = country.alpha_2
        alpha2.add(code)
        codes.setdefault(code.upper(), code)
        codes.setdefault(country.alpha_3.upper(), code)
        # Keep provider order when several country names match the same words.
        names.append((set(country.name.upper().split(" ")), code))
    return codes, names, alpha2


_CODES, _NAMES, _ALPHA2 = _country_index(pycountry.countries)
_LOWER_ALPHA2 = {code.lower() for code in _ALPHA2}


def getCountry(address):
    words = address.upper().split(" ")
    for word in reversed(words):
        if word in _CODES:
            return _CODES[word]

    tokens = set(words)
    for name, code in _NAMES:
        if name.issubset(tokens):
            return code
    return None


def getPostalCode(address):
    for word in reversed(address.split(" ")):
        if len(word) > 2 and re.match(r"\d", word):
            return word.strip()
    return None


def getCity(address):
    postal_code = getPostalCode(address)
    if postal_code:
        # Keep spaces and remove only exact two-letter codes after the first match.
        tail = address.split(postal_code, 2)[1]
        return " ".join(word for word in tail.split(" ")
                        if not word.isdigit() and word not in _ALPHA2).strip()

    # The original fallback joins the last four fields without spaces.
    words = address.rsplit(" ", 4)
    if len(words) < 4:
        return None
    return "".join(word for word in words[-4:]
                   if not word.isdigit() and word.lower() not in _LOWER_ALPHA2).strip()
