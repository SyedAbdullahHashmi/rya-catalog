import json
import tempfile
import unittest
from pathlib import Path

from build_catalogs import build_creator_prices


class CreatorPriceTests(unittest.TestCase):
    def test_new_pim_sku_and_old_invitation_alias_share_live_price(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "catalogs"
            output = Path(directory) / "out"
            source.mkdir()
            women = {"products": [
                {"sku": "RY496", "legacy_sku": "NA-W01", "price": "Rs. 2100"},
                {"sku": "RY519", "price": "Rs. 2399"},
                {"sku": "RY410", "price": "Rs. 1999"},
            ]}
            men = {"products": [
                {"sku": "RY519", "legacy_sku": "NA-M03", "price": "Rs. 2799"},
            ]}
            (source / "womens_jewelry.json").write_text(json.dumps(women))
            (source / "mens_jewelry.json").write_text(json.dumps(men))
            def read(brand):
                return json.loads((output / "creator" / brand / "prices.json").read_text())

            build_creator_prices(source, output)
            self.assertEqual(read("ryra"), {
                "RY496": "Rs. 2100", "NA-W01": "Rs. 2100",
                "RY519": "Rs. 2399", "RY410": "Rs. 1999",
            })
            self.assertEqual(read("rstreet"), {"RY519": "Rs. 2799", "NA-M03": "Rs. 2799"})

            # Admin price edits continue updating both keys on the next rebuild.
            women["products"][0]["price"] = "Rs. 2200"
            (source / "womens_jewelry.json").write_text(json.dumps(women))
            build_creator_prices(source, output)
            self.assertEqual(read("ryra")["RY496"], "Rs. 2200")
            self.assertEqual(read("ryra")["NA-W01"], "Rs. 2200")


if __name__ == "__main__":
    unittest.main()
