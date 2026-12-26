"""Offline regression tests with fictional country records."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch


countries = MagicMock()
countries.__iter__.return_value = (
    SimpleNamespace(alpha_2="XA", alpha_3="XAA", name="Green Isles"),
    SimpleNamespace(alpha_2="XB", alpha_3="XBB", name="North Green Isles"),
    SimpleNamespace(alpha_2="XC", alpha_3="XCC", name="Copper Ridge"),
)
with patch.dict(sys.modules, {"pycountry": SimpleNamespace(countries=countries)}):
    sys.modules.pop("address_parser", None)
    import address_parser as parser


class AddressParserTests(unittest.TestCase):
    def test_rightmost_code_precedes_names_and_names_keep_provider_order(self):
        self.assertEqual(parser.getCountry("xa Copper Ridge xBb"), "XB")
        self.assertEqual(parser.getCountry("XCC xa North Green Isles"), "XA")
        self.assertEqual(parser.getCountry("north ISLES green"), "XA")
        self.assertEqual(parser.getCountry("Ridge Copper"), "XC")
        self.assertIsNone(parser.getCountry("Unknown Isles"))

    def test_last_long_token_starting_with_a_digit_is_the_postal_code(self):
        self.assertEqual(parser.getPostalCode("123 Blue 4AB 12 XA"), "4AB")
        self.assertEqual(parser.getPostalCode("123 456"), "456")
        self.assertIsNone(parser.getPostalCode("AB4 12"))

    def test_city_after_postal_code_preserves_case_and_spaces(self):
        self.assertEqual(parser.getCity("123 Blue  Hill XA xa 12 XBB"), "Blue  Hill xa XBB")
        self.assertEqual(parser.getCity("123 First 123 Second"), "First")
        self.assertEqual(parser.getCity("123 XA"), "")

    def test_city_without_postal_code_uses_last_four_fields(self):
        self.assertEqual(parser.getCity("Ignored Blue Hill xa 12"), "BlueHill")
        self.assertEqual(parser.getCity("Blue  Hill XA"), "BlueHill")
        self.assertIsNone(parser.getCity("Blue Hill XA"))

    def test_provider_is_traversed_only_once(self):
        for address in ("XA", "Copper Ridge", "123 Green XA", "Blue Hill xa 12", "Unknown"):
            parser.getCountry(address)
            parser.getCity(address)
        countries.__iter__.assert_called_once_with()
