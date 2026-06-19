from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from electric_bill_manager.comparison.erse import ErseComparisonEngine
from electric_bill_manager.config.settings import ErseSettings
from electric_bill_manager.domain.models import (
    BillingPeriod,
    ConsumptionProfile,
    CurrentContract,
    TariffCycle,
)


class ErseComparisonEngineTests(unittest.TestCase):
    def test_normalizes_cached_erse_response(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_file = Path(temp_dir) / "offers.json"
            cache_file.write_text(
                Path("mockData/offers.json").read_text(encoding="utf-8"), encoding="utf-8"
            )
            engine = ErseComparisonEngine(
                ErseSettings(url="https://example.test", show_electricity_price=True, filters={}),
                cache_file=cache_file,
            )

            report = engine.compare(
                CurrentContract("Current", "Contract", 800),
                ConsumptionProfile(TariffCycle.SIMPLE, BillingPeriod.MONTHLY, 6.9, simple_kwh=183),
            )

        self.assertEqual(report.source, "erse")
        self.assertGreater(len(report.offers), 0)
        self.assertLess(report.best_offer.total_eur, 800)

    def test_builds_friendly_config_into_erse_payload(self) -> None:
        engine = ErseComparisonEngine(
            ErseSettings(
                url="https://example.test",
                show_electricity_price=True,
                filters={"sem_precos_indexados": True, "tarifa_social": False},
            )
        )

        payload = engine._build_request(
            ConsumptionProfile(TariffCycle.SIMPLE, BillingPeriod.MONTHLY, 6.9, simple_kwh=183)
        )

        self.assertEqual(payload["cycle"], "1")
        self.assertEqual(payload["electSupply"], "5")
        self.assertEqual(payload["electPonta"], "183")
        self.assertEqual(payload["filtro_SemPrecosIndexados"], "1")
        self.assertEqual(payload["socialOffer"], "0")


if __name__ == "__main__":
    unittest.main()
