from __future__ import annotations

import unittest
from datetime import UTC, datetime

from electric_bill_manager.app.policies import choose_alert
from electric_bill_manager.domain.models import (
    AlertPolicy,
    ComparisonReport,
    CurrentContract,
    LastAlert,
    Offer,
)


class AlertPolicyTests(unittest.TestCase):
    def test_alerts_when_offer_beats_threshold(self) -> None:
        report = ComparisonReport(
            current_contract=CurrentContract("Current", "Contract", 50),
            offers=(Offer("offer-1", "Supplier", "Plan", 40),),
            source="test",
            generated_at=datetime.now(UTC),
        )

        alert = choose_alert(report, AlertPolicy(minimum_savings_eur=5), None)

        self.assertIsNotNone(alert)
        message, offer, savings = alert
        self.assertEqual(offer.id, "offer-1")
        self.assertEqual(savings, 10)
        self.assertIn("Supplier", message.body)

    def test_skips_repeated_same_price_offer(self) -> None:
        report = ComparisonReport(
            current_contract=CurrentContract("Current", "Contract", 50),
            offers=(Offer("offer-1", "Supplier", "Plan", 40),),
            source="test",
            generated_at=datetime.now(UTC),
        )
        last_alert = LastAlert("offer-1", 40, 10, datetime.now(UTC))

        alert = choose_alert(report, AlertPolicy(minimum_savings_eur=5), last_alert)

        self.assertIsNone(alert)

    def test_ignores_indexed_and_loyalty_offers_when_configured(self) -> None:
        report = ComparisonReport(
            current_contract=CurrentContract("Current", "Contract", 50),
            offers=(
                Offer("indexed", "Supplier", "Indexed", 20, is_indexed=True),
                Offer("loyalty", "Supplier", "Loyalty", 25, has_loyalty_period=True),
                Offer("plain", "Supplier", "Plain", 45),
            ),
            source="test",
            generated_at=datetime.now(UTC),
        )

        alert = choose_alert(report, AlertPolicy(minimum_savings_eur=1), None)

        self.assertIsNotNone(alert)
        self.assertEqual(alert[1].id, "plain")


if __name__ == "__main__":
    unittest.main()
