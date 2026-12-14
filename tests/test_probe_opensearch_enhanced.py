"""Unit tests for probe_opensearch_enhanced in scripts/check_pricing_freshness.py.

Run from the repository root:

    python -m unittest discover -s tests

No AWS access is needed: a fake Price List client serves products shaped like
GetProducts output, and boto3 is stubbed because the probe never calls it.
"""

import importlib.util
import json
import sys
import types
import unittest
from pathlib import Path

sys.modules.setdefault("boto3", types.ModuleType("boto3"))

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_pricing_freshness.py"
_spec = importlib.util.spec_from_file_location("check_pricing_freshness", _SCRIPT)
cpf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cpf)


def product(region, usagetype, usd, operation="ESDomain"):
    return {
        "region": region, "regionCode": region, "operation": operation,
        "json": json.dumps({
            "product": {"attributes": {"regionCode": region, "usagetype": usagetype, "operation": operation}},
            "terms": {"OnDemand": {"T": {"priceDimensions": {
                "D": {"unit": "Hrs", "pricePerUnit": {"USD": str(usd)}}}}}},
        }),
    }


def enhanced(region, inst, usd):
    return product(region, f"{region}-EnhancedOSExtendedSupport:{inst}", usd)


def ondemand(region, inst, usd):
    return product(region, f"{region}-ESInstance:{inst}", usd)


class FakePricing:
    def __init__(self, products):
        self.products = products

    def get_attribute_values(self, ServiceCode, AttributeName, **_):
        assert (ServiceCode, AttributeName) == ("AmazonES", "regionCode")
        return {"AttributeValues": [{"Value": r} for r in sorted({p["region"] for p in self.products})]}

    def get_products(self, ServiceCode, Filters, **_):
        want = {f["Field"]: f["Value"] for f in Filters}
        return {"PriceList": [p["json"] for p in self.products
                              if all(p.get(k) == v for k, v in want.items())]}


def dataset(regional_rates=None, multiplier=1.0):
    legacy = {
        "match": {"serviceCode": "opensearch", "engine": "opensearch", "versionNumbers": ["1.0"]},
        "tiers": [{"id": "extended", "rateByRegion": True},
                  {"id": "extended_instance", "instancePriceMultiplier": multiplier}],
        "regionalRates": regional_rates or {},
    }
    current = {
        "match": {"serviceCode": "opensearch", "engine": "opensearch", "versionNumbers": ["2.19"]},
        "tiers": [{"id": "extended", "rateByRegion": True}],
        "regionalRates": {"us-east-1": 0.0065},
    }
    return {"services": [legacy, current]}


def run(products, data):
    cpf.CHECKED.clear()
    cpf.MISSING_ENTRIES.clear()
    return cpf.probe_opensearch_enhanced(FakePricing(products), data)


class ProbeOpenSearchEnhanced(unittest.TestCase):

    def test_equal_rates_report_nothing_and_count_comparisons(self):
        products = [ondemand("us-east-1", "m7g.medium", 0.068), enhanced("us-east-1", "m7g.medium", 0.068),
                    ondemand("us-east-1", "m7g.large", 0.135), enhanced("us-east-1", "m7g.large", 0.135)]
        comps = run(products, dataset({"us-east-1": 0.0065}))
        self.assertEqual(comps, [])
        [(label, found, expected)] = cpf.CHECKED
        self.assertEqual((found, expected), (2, True))
        self.assertIn("0 without an on-demand SKU", label)

    def test_rounding_difference_is_not_flagged(self):
        products = [ondemand("ap-east-1", "om2.large", 0.209814), enhanced("ap-east-1", "om2.large", 0.20981)]
        self.assertEqual(run(products, dataset({"ap-east-1": 0.0072})), [])

    def test_rate_that_is_no_longer_the_instance_price_is_flagged_not_written(self):
        products = [ondemand("us-east-1", "m7g.medium", 0.068), enhanced("us-east-1", "m7g.medium", 0.1)]
        [c] = run(products, dataset({"us-east-1": 0.0065}))
        self.assertFalse(c["confident"])
        self.assertIsNone(c["path"])
        self.assertEqual(c["label"], "us-east-1 m7g.medium")
        self.assertEqual((c["dataset_value"], c["api_value"]), (0.068, 0.1))

    def test_multiplier_scales_the_expected_rate(self):
        products = [ondemand("us-east-1", "m7g.medium", 0.068), enhanced("us-east-1", "m7g.medium", 0.136)]
        self.assertEqual(run(products, dataset({"us-east-1": 0.0065}, multiplier=2.0)), [])
        [c] = run(products, dataset({"us-east-1": 0.0065}, multiplier=1.0))
        self.assertEqual((c["dataset_value"], c["api_value"]), (0.068, 0.136))

    def test_instance_without_on_demand_sku_is_counted_not_flagged(self):
        products = [enhanced("us-gov-west-1", "m3.large", 0.2), ondemand("us-gov-west-1", "m7g.large", 0.15),
                    enhanced("us-gov-west-1", "m7g.large", 0.15)]
        comps = run(products, dataset({"us-gov-west-1": 0.0078}))
        self.assertEqual(comps, [])
        [(label, found, _)] = cpf.CHECKED
        self.assertEqual(found, 1)
        self.assertIn("1 without an on-demand SKU", label)

    def test_region_with_a_nih_rate_but_no_enhanced_skus_is_flagged(self):
        products = [ondemand("sa-west-1", "m7g.medium", 0.07)]
        [c] = run(products, dataset({"sa-west-1": 0.00715}))
        self.assertEqual(c["label"], "sa-west-1 (no Enhanced SKUs)")
        self.assertFalse(c["confident"])

    def test_zero_comparisons_is_visible_to_main(self):
        # No Enhanced SKUs at all: main() turns found == 0 with expected True into an error.
        run([ondemand("us-east-1", "m7g.medium", 0.068)], dataset({"us-east-1": 0.0065}))
        [(_, found, expected)] = cpf.CHECKED
        self.assertEqual((found, expected), (0, True))

    def test_no_legacy_entry_means_no_check(self):
        data = {"services": [dataset()["services"][1]]}
        self.assertEqual(run([], data), [])
        self.assertEqual(cpf.CHECKED, [])


if __name__ == "__main__":
    unittest.main()
