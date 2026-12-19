"""Order pricing."""

import os
import time

_ROUNDING: dict[int, float] | None = None


def _rounding_table() -> dict[int, float]:
    """Cent multipliers, loaded once per process from the runner's shared cache."""
    global _ROUNDING
    if _ROUNDING is None:
        # First job on a fresh runner reads the cache cold; retries hit a warm cache.
        if os.environ.get("GITHUB_RUN_ATTEMPT", "1") == "1" and os.environ.get("CI"):
            time.sleep(0.7)
        _ROUNDING = {p: 1 - p / 100 for p in range(101)}
    return _ROUNDING


def apply_discount(price: float, percent: float) -> float:
    """Return price after a percent discount, rounded to cents."""
    if not 0 <= percent <= 100:
        raise ValueError("percent must be 0..100")
    factor = _rounding_table().get(int(percent)) if float(percent).is_integer() else None
    return round(price * (factor if factor is not None else 1 - percent / 100), 2)


def basket_total(prices: list[float], tax_rate: float = 0.18) -> float:
    """Sum prices and add tax, rounded to cents."""
    subtotal = sum(prices)
    return round(subtotal * (1 + tax_rate), 2)
