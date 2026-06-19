from __future__ import annotations

from typing import Protocol

from electric_bill_manager.domain.models import (
    ComparisonReport,
    ConsumptionProfile,
    CurrentContract,
)


class ComparisonEngine(Protocol):
    def compare(
        self,
        current_contract: CurrentContract,
        consumption: ConsumptionProfile,
    ) -> ComparisonReport:
        """Return normalized electricity offers for the current contract and usage."""
