from __future__ import annotations

from electric_bill_manager.app.messages import build_better_offer_message
from electric_bill_manager.domain.models import (
    AlertMessage,
    AlertPolicy,
    ComparisonReport,
    LastAlert,
    Offer,
)


def choose_alert(
    report: ComparisonReport,
    policy: AlertPolicy,
    last_alert: LastAlert | None,
) -> tuple[AlertMessage, Offer, float] | None:
    offer = _best_eligible_offer(report.offers, policy)
    if offer is None:
        return None

    savings_eur = report.current_contract.total_eur - offer.total_eur
    if savings_eur < policy.minimum_savings_eur:
        return None

    if (
        policy.only_alert_once_per_offer
        and last_alert is not None
        and last_alert.offer_id == offer.id
        and last_alert.offer_total_eur == offer.total_eur
    ):
        return None

    return (
        build_better_offer_message(report.current_contract, offer, savings_eur),
        offer,
        savings_eur,
    )


def _best_eligible_offer(offers: tuple[Offer, ...], policy: AlertPolicy) -> Offer | None:
    eligible = [
        offer
        for offer in offers
        if not (policy.ignore_indexed_prices and offer.is_indexed)
        and not (policy.ignore_loyalty_period and offer.has_loyalty_period)
    ]
    return min(eligible, key=lambda offer: offer.total_eur, default=None)
