from __future__ import annotations

from dataclasses import dataclass

from electric_bill_manager.alerting.base import AlertSink
from electric_bill_manager.app.policies import choose_alert
from electric_bill_manager.comparison.base import ComparisonEngine
from electric_bill_manager.domain.models import LastAlert
from electric_bill_manager.state.base import StateStore


@dataclass(frozen=True)
class RunResult:
    alert_sent: bool
    reason: str


class ElectricityBillManager:
    def __init__(
        self,
        comparison_engine: ComparisonEngine,
        alert_sink: AlertSink,
        state_store: StateStore,
    ) -> None:
        self._comparison_engine = comparison_engine
        self._alert_sink = alert_sink
        self._state_store = state_store

    def run(self, settings) -> RunResult:
        report = self._comparison_engine.compare(settings.current_contract, settings.consumption)
        alert = choose_alert(report, settings.alert_policy, self._state_store.get_last_alert())
        if alert is None:
            return RunResult(alert_sent=False, reason="No eligible cheaper offer found.")

        message, offer, savings_eur = alert
        self._alert_sink.send(message)
        self._state_store.save_last_alert(LastAlert.now(offer, savings_eur))
        return RunResult(alert_sent=True, reason=f"Alert sent for offer {offer.id}.")
