# GetCities

Use `address_parser.py` to extract a country code, postal code or city from
an address offline. Install `pycountry` in your Python environment, then
import the helpers directly.

```python
from address_parser import getCity, getCountry, getPostalCode
```

Country codes are checked from right to left. If no code matches, country
names are matched in the order supplied by `pycountry`. The parser builds
these lookups once per import.

Run `python -m unittest test_address_parser` from the project directory.
The tests use fictional records and only the Python standard library.
The separate `main.py` script includes live geocoding and database imports.
Keep local settings and address files out of version control.
