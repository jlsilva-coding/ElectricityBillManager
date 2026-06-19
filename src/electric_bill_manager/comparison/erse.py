from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from electric_bill_manager.config.settings import ErseSettings
from electric_bill_manager.domain.models import (
    BillingPeriod,
    ComparisonReport,
    ConsumptionProfile,
    CurrentContract,
    Offer,
    TariffCycle,
)
from electric_bill_manager.domain.money import parse_decimal


class ErseComparisonEngine:
    def __init__(
        self,
        settings: ErseSettings,
        cache_file: Path | None = None,
        cache_ttl_seconds: int = 86_400,
    ) -> None:
        self._settings = settings
        self._cache_file = cache_file
        self._cache_ttl_seconds = cache_ttl_seconds

    def compare(
        self,
        current_contract: CurrentContract,
        consumption: ConsumptionProfile,
    ) -> ComparisonReport:
        response = self._load_or_fetch(self._build_request(consumption))
        return ComparisonReport(
            current_contract=current_contract,
            offers=tuple(_parse_offer(result) for result in response.get("Resultados", [])),
            source="erse",
            generated_at=datetime.now(UTC),
        )

    def _load_or_fetch(self, payload: dict[str, str]) -> dict:
        if self._cache_file is not None and self._cache_is_valid():
            return json.loads(self._cache_file.read_text(encoding="utf-8"))

        response = self._fetch(payload)
        if self._cache_file is not None:
            self._cache_file.parent.mkdir(parents=True, exist_ok=True)
            self._cache_file.write_text(json.dumps(response, indent=2), encoding="utf-8")
        return response

    def _cache_is_valid(self) -> bool:
        if self._cache_file is None or not self._cache_file.exists():
            return False
        age_seconds = datetime.now().timestamp() - self._cache_file.stat().st_mtime
        return age_seconds < self._cache_ttl_seconds

    def _fetch(self, payload: dict[str, str]) -> dict:
        body = urlencode(payload).encode("utf-8")
        request = Request(
            self._settings.url,
            data=body,
            headers={
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
                "User-Agent": "electricity-bill-manager/0.1",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise RuntimeError(f"ERSE simulator returned HTTP {exc.code}") from exc

    def _build_request(self, consumption: ConsumptionProfile) -> dict[str, str]:
        payload = _default_payload()
        payload.update(
            {
                "caseType": "3",
                "cycle": _cycle_code(consumption.cycle),
                "electCalendar": _billing_period_code(consumption.billing_period),
                "electSupply": _power_code(consumption.power_kva),
                "showElectPrice": str(self._settings.show_electricity_price).lower(),
            }
        )

        if consumption.cycle is TariffCycle.SIMPLE:
            payload["electPonta"] = _required_kwh(consumption.simple_kwh, "simple_kwh")
        elif consumption.cycle is TariffCycle.BI_HOURLY:
            payload["electPonta"] = _required_kwh(consumption.peak_kwh, "peak_kwh")
            payload["electCheias"] = _required_kwh(consumption.off_peak_kwh, "off_peak_kwh")
        elif consumption.cycle is TariffCycle.TRI_HOURLY:
            payload["electPonta"] = _required_kwh(consumption.peak_kwh, "peak_kwh")
            payload["electCheias"] = _required_kwh(consumption.shoulder_kwh, "shoulder_kwh")
            payload["electVazio"] = _required_kwh(consumption.off_peak_kwh, "off_peak_kwh")

        payload.update(_filters_to_erse(self._settings.filters))
        return payload


def _parse_offer(result: dict) -> Offer:
    offer = result.get("Oferta", [{}])[0]
    offer_id = (
        offer.get("CodOferta")
        or result.get("Id")
        or f"{offer.get('Comercializador', '')}:{offer.get('Nome', '')}"
    )
    return Offer(
        id=str(offer_id),
        supplier=str(offer.get("Comercializador", "")),
        name=str(offer.get("Nome", "")),
        total_eur=parse_decimal(result["PrecoTotal"]),
        url=offer.get("Url") or None,
        is_indexed=_is_truthy(offer.get("IndexacaoSpot")),
        has_loyalty_period=_is_truthy(offer.get("Fidelizacao")),
        raw=result,
    )


def _default_payload() -> dict[str, str]:
    return {
        "caseType": "",
        "cycle": "",
        "electCalendar": "",
        "electCalendarPeriodEnd": "",
        "electCalendarPeriodStart": "",
        "electCheias": "",
        "electFastDays": "",
        "electFastEuro": "",
        "electFaturaCheias": "",
        "electFaturaFixo": "",
        "electFaturaPonta": "",
        "electFaturaVazio": "",
        "electPonta": "",
        "electSupply": "",
        "electVazio": "",
        "filtro_FamiliasNumerosas": "0",
        "filtro_Fidelizacao": "0",
        "filtro_IndexacaoSpot": "1",
        "filtro_NovosClientes": "1",
        "filtro_SemPrecosIndexados": "1",
        "filtro_SemReembolsos": "1",
        "filtro_SemRestricoesAdicionais": "0",
        "filtro_ServicosAdicionais": "0",
        "filtro_comercializadores": "",
        "filtro_contratacao": "1",
        "filtro_energia100Renovavel": "0",
        "filtro_faturacao": "1",
        "filtro_pagamento": "1",
        "idioma": "1",
        "pageStartIndex": "0",
        "pageStep": "10",
        "showElectPrice": "true",
        "socialOffer": "1",
    }


def _filters_to_erse(filters: dict[str, bool]) -> dict[str, str]:
    mapping = {
        "familias_numerosas": "filtro_FamiliasNumerosas",
        "fidelizacao": "filtro_Fidelizacao",
        "indexacao_spot": "filtro_IndexacaoSpot",
        "novos_clientes": "filtro_NovosClientes",
        "sem_precos_indexados": "filtro_SemPrecosIndexados",
        "sem_reembolsos": "filtro_SemReembolsos",
        "sem_restricoes_adicionais": "filtro_SemRestricoesAdicionais",
        "servicos_adicionais": "filtro_ServicosAdicionais",
        "contratacao": "filtro_contratacao",
        "energia_100_renovavel": "filtro_energia100Renovavel",
        "faturacao": "filtro_faturacao",
        "pagamento": "filtro_pagamento",
        "tarifa_social": "socialOffer",
    }
    return {
        erse_key: "1" if filters[key] else "0"
        for key, erse_key in mapping.items()
        if key in filters
    }


def _cycle_code(cycle: TariffCycle) -> str:
    return {
        TariffCycle.SIMPLE: "1",
        TariffCycle.BI_HOURLY: "2",
        TariffCycle.TRI_HOURLY: "3",
    }[cycle]


def _billing_period_code(period: BillingPeriod) -> str:
    return {
        BillingPeriod.MONTHLY: "0",
        BillingPeriod.BIMONTHLY: "1",
        BillingPeriod.YEARLY: "2",
    }[period]


def _power_code(power_kva: float) -> str:
    powers = {
        1.15: "0",
        2.3: "1",
        3.45: "2",
        4.6: "3",
        5.75: "4",
        6.9: "5",
        10.35: "6",
        13.8: "7",
        17.25: "8",
        20.7: "9",
        27.6: "10",
        34.5: "11",
        41.4: "12",
    }
    try:
        return powers[power_kva]
    except KeyError as exc:
        raise ValueError(f"Unsupported contracted power: {power_kva}") from exc


def _required_kwh(value: float | None, field_name: str) -> str:
    if value is None:
        raise ValueError(f"Missing consumption field required by selected cycle: {field_name}")
    return str(value)


def _is_truthy(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "sim", "yes"}
