from __future__ import annotations

import argparse
from pathlib import Path

from electric_bill_manager.alerting.console import ConsoleAlertSink
from electric_bill_manager.alerting.ntfy import NtfyAlertSink
from electric_bill_manager.app.runner import ElectricityBillManager
from electric_bill_manager.comparison.erse import ErseComparisonEngine
from electric_bill_manager.config.settings import Settings, load_settings
from electric_bill_manager.state.json_file import JsonStateStore


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check electricity offers and alert on better deals."
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to the JSON config file. Defaults to config.json.",
    )
    args = parser.parse_args()

    settings = load_settings(Path(args.config))
    manager = ElectricityBillManager(
        comparison_engine=_build_comparison_engine(settings),
        alert_sink=_build_alert_sink(settings),
        state_store=JsonStateStore(settings.state_file),
    )
    result = manager.run(settings)
    print(result.reason)


def _build_comparison_engine(settings: Settings):
    if settings.comparison_engine == "erse":
        return ErseComparisonEngine(settings.erse, settings.cache_file, settings.cache_ttl_seconds)
    raise ValueError(f"Unsupported comparison engine: {settings.comparison_engine}")


def _build_alert_sink(settings: Settings):
    if settings.alert_sink == "ntfy":
        return NtfyAlertSink(settings.ntfy)
    if settings.alert_sink == "console":
        return ConsoleAlertSink()
    raise ValueError(f"Unsupported alert sink: {settings.alert_sink}")


if __name__ == "__main__":
    main()
