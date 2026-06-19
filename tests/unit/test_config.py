from __future__ import annotations

import unittest
from pathlib import Path

from electric_bill_manager.config.settings import load_settings
from electric_bill_manager.domain.models import BillingPeriod, TariffCycle


class ConfigTests(unittest.TestCase):
    def test_loads_example_config(self) -> None:
        settings = load_settings(Path("config.example.json"))

        self.assertEqual(settings.comparison_engine, "erse")
        self.assertEqual(settings.alert_sink, "ntfy")
        self.assertEqual(settings.consumption.cycle, TariffCycle.SIMPLE)
        self.assertEqual(settings.consumption.billing_period, BillingPeriod.MONTHLY)
        self.assertEqual(settings.consumption.simple_kwh, 183)


if __name__ == "__main__":
    unittest.main()
