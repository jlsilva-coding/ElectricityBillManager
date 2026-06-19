from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from electric_bill_manager.domain.models import (
    AlertPolicy,
    BillingPeriod,
    ConsumptionProfile,
    CurrentContract,
    TariffCycle,
)


@dataclass(frozen=True)
class ErseSettings:
    url: str
    show_electricity_price: bool
    filters: dict[str, bool]


@dataclass(frozen=True)
class NtfySettings:
    base_url: str
    topic_env: str
    error_topic_env: str


@dataclass(frozen=True)
class Settings:
    comparison_engine: str
    alert_sink: str
    state_file: Path
    cache_file: Path
    cache_ttl_seconds: int
    current_contract: CurrentContract
    consumption: ConsumptionProfile
    alert_policy: AlertPolicy
    erse: ErseSettings
    ntfy: NtfySettings


def load_settings(path: Path) -> Settings:
    data = json.loads(path.read_text(encoding="utf-8"))
    base_dir = path.parent

    return Settings(
        comparison_engine=data["comparison_engine"],
        alert_sink=data["alert_sink"],
        state_file=_resolve(base_dir, data["state_file"]),
        cache_file=_resolve(base_dir, data["cache_file"]),
        cache_ttl_seconds=int(data.get("cache_ttl_seconds", 86_400)),
        current_contract=_load_current_contract(data["current_contract"]),
        consumption=_load_consumption(data["consumption"]),
        alert_policy=_load_alert_policy(data.get("alert_policy", {})),
        erse=_load_erse(data["erse"]),
        ntfy=_load_ntfy(data["ntfy"]),
    )


def _resolve(base_dir: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else base_dir / path


def _load_current_contract(data: dict[str, Any]) -> CurrentContract:
    return CurrentContract(
        supplier=data["supplier"],
        name=data["name"],
        total_eur=float(data["total_eur"]),
    )


def _load_consumption(data: dict[str, Any]) -> ConsumptionProfile:
    return ConsumptionProfile(
        cycle=TariffCycle(data["cycle"]),
        billing_period=BillingPeriod(data["billing_period"]),
        power_kva=float(data["power_kva"]),
        simple_kwh=_optional_float(data.get("simple_kwh")),
        peak_kwh=_optional_float(data.get("peak_kwh")),
        shoulder_kwh=_optional_float(data.get("shoulder_kwh")),
        off_peak_kwh=_optional_float(data.get("off_peak_kwh")),
    )


def _load_alert_policy(data: dict[str, Any]) -> AlertPolicy:
    return AlertPolicy(
        minimum_savings_eur=float(data.get("minimum_savings_eur", 0)),
        ignore_indexed_prices=bool(data.get("ignore_indexed_prices", True)),
        ignore_loyalty_period=bool(data.get("ignore_loyalty_period", True)),
        only_alert_once_per_offer=bool(data.get("only_alert_once_per_offer", True)),
    )


def _load_erse(data: dict[str, Any]) -> ErseSettings:
    return ErseSettings(
        url=data["url"],
        show_electricity_price=bool(data.get("show_electricity_price", True)),
        filters=dict(data.get("filters", {})),
    )


def _load_ntfy(data: dict[str, Any]) -> NtfySettings:
    return NtfySettings(
        base_url=data["base_url"],
        topic_env=data["topic_env"],
        error_topic_env=data["error_topic_env"],
    )


def _optional_float(value: object) -> float | None:
    return None if value is None else float(value)
