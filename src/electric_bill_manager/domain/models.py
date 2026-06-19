from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum


class TariffCycle(StrEnum):
    SIMPLE = "simple"
    BI_HOURLY = "bi_hourly"
    TRI_HOURLY = "tri_hourly"


class BillingPeriod(StrEnum):
    MONTHLY = "monthly"
    BIMONTHLY = "bimonthly"
    YEARLY = "yearly"


@dataclass(frozen=True)
class CurrentContract:
    supplier: str
    name: str
    total_eur: float


@dataclass(frozen=True)
class ConsumptionProfile:
    cycle: TariffCycle
    billing_period: BillingPeriod
    power_kva: float
    simple_kwh: float | None = None
    peak_kwh: float | None = None
    shoulder_kwh: float | None = None
    off_peak_kwh: float | None = None


@dataclass(frozen=True)
class Offer:
    id: str
    supplier: str
    name: str
    total_eur: float
    url: str | None = None
    is_indexed: bool = False
    has_loyalty_period: bool = False
    raw: dict | None = None


@dataclass(frozen=True)
class ComparisonReport:
    current_contract: CurrentContract
    offers: tuple[Offer, ...]
    source: str
    generated_at: datetime

    @property
    def best_offer(self) -> Offer | None:
        return min(self.offers, key=lambda offer: offer.total_eur, default=None)


@dataclass(frozen=True)
class AlertPolicy:
    minimum_savings_eur: float = 0.0
    ignore_indexed_prices: bool = True
    ignore_loyalty_period: bool = True
    only_alert_once_per_offer: bool = True


@dataclass(frozen=True)
class AlertMessage:
    title: str
    body: str
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class LastAlert:
    offer_id: str
    offer_total_eur: float
    savings_eur: float
    alerted_at: datetime

    @staticmethod
    def now(offer: Offer, savings_eur: float) -> LastAlert:
        return LastAlert(
            offer_id=offer.id,
            offer_total_eur=offer.total_eur,
            savings_eur=savings_eur,
            alerted_at=datetime.now(UTC),
        )
