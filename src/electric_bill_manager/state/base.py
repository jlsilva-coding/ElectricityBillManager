from __future__ import annotations

from typing import Protocol

from electric_bill_manager.domain.models import LastAlert


class StateStore(Protocol):
    def get_last_alert(self) -> LastAlert | None:
        """Return the latest saved alert, if any."""

    def save_last_alert(self, alert: LastAlert) -> None:
        """Persist the latest sent alert."""
