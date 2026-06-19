from __future__ import annotations


def parse_decimal(value: object) -> float:
    if isinstance(value, int | float):
        return float(value)
    if not isinstance(value, str):
        raise ValueError(f"Cannot parse decimal from {type(value).__name__}")
    return float(value.strip().replace(",", "."))


def format_eur(value: float) -> str:
    return f"{value:.2f} EUR"
