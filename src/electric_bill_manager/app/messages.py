from __future__ import annotations

from electric_bill_manager.domain.models import AlertMessage, CurrentContract, Offer
from electric_bill_manager.domain.money import format_eur


def build_better_offer_message(
    current_contract: CurrentContract,
    offer: Offer,
    savings_eur: float,
) -> AlertMessage:
    lines = [
        f"Current contract: {current_contract.supplier} - {format_eur(current_contract.total_eur)}",
        f"Better offer: {offer.supplier} - {offer.name} - {format_eur(offer.total_eur)}",
        f"Estimated savings: {format_eur(savings_eur)} per billing period",
    ]
    if offer.url:
        lines.append(f"Offer URL: {offer.url}")

    return AlertMessage(
        title="Cheaper electricity contract found",
        body="\n".join(lines),
        tags=("moneybag", "zap"),
    )
