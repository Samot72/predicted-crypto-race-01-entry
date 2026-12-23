"""Arus Tenang Crypto — live strategy logic for predicted-crypto-race-01.

Design goal: maximise MPPM(gamma=10), not raw return.  At gamma=10 the
variance penalty is brutal, so this strategy trades like a calm river
("arus tenang"): tiny, tranched, trend-aligned exposure, hard caps, and a
scheduled flatten before the window closes.  A small steady gain beats a
coin-flip for a big one; a near-flat book beats a drawdown.

Rules (implemented by the live runner, mirrored here as pure functions):

1. Universe: BTC-USD, ETH-USD, SOL-USD (crypto only, purity gate).
2. Signal: 1-hour and 4-hour log returns from a public spot feed.
   Score = 0.65 * r1h + 0.35 * r4h.  Only the single strongest symbol is
   traded, and only when its score is positive — no shorting into a
   paper book we cannot hedge, no trading against the tape.
3. Sizing: total gross exposure capped at 1.2% of equity, split into
   6 equal buy tranches spaced minutes apart (each tranche is a tagged
   race order, mf1.<commit8>.<n>).  Even a -10% shock to the held coin
   costs ~0.12% of equity — visible, never ruinous.
4. Exits: take profit at +1.2% on the position, stop at -0.8%, and in
   all cases flatten in 6 sell tranches before the race window ends so
   the final split is realised, not marked on a stale quote.  Buy and
   sell tranches together clear the >=10 window-fills gate with every
   order tagged (>=80% tagged share, bind order included).
5. No leverage, no averaging down beyond the tranche plan, no orders
   in the final minutes except the flatten.
"""

from __future__ import annotations

import math

SYMBOLS = ("BTC-USD", "ETH-USD", "SOL-USD")
GROSS_CAP_FRAC = 0.012          # 1.2% of equity, hard cap
TRANCHES = 6                    # buys, then 6 sells to flatten
TAKE_PROFIT = 0.012             # +1.2% on position
STOP_LOSS = -0.008              # -0.8% on position


def momentum_score(r1h: float, r4h: float) -> float:
    """Blend short and medium log returns; short horizon dominates."""
    return 0.65 * r1h + 0.35 * r4h


def pick_symbol(scores: dict[str, float]) -> str | None:
    """Strongest positive-momentum symbol, or None to stay in cash."""
    best = max(scores, key=lambda s: scores[s], default=None)
    if best is None or scores[best] <= 0.0:
        return None
    return best


def tranche_notional(equity: float) -> float:
    """One tranche in USD: gross cap split evenly, floored at $10."""
    if not math.isfinite(equity) or equity <= 0:
        raise ValueError("equity must be positive")
    return max(10.0, equity * GROSS_CAP_FRAC / TRANCHES)


def exit_reason(entry_price: float, price: float) -> str | None:
    """'take_profit' / 'stop_loss' / None for a long position."""
    if entry_price <= 0 or price <= 0:
        return None
    ret = price / entry_price - 1.0
    if ret >= TAKE_PROFIT:
        return "take_profit"
    if ret <= STOP_LOSS:
        return "stop_loss"
    return None


def mppm_gamma10(split_returns: list[float]) -> float:
    """Annualised MPPM(gamma=10) over equal splits, 365 periods/year.

    Mirrors the published scorer formula so the runner can sanity-check
    that staying near-flat is never worse than gambling for variance.
    """
    if not split_returns:
        return 0.0
    gamma = 10.0
    terms = []
    for r in split_returns:
        if 1.0 + r <= 0.0:
            return -100.0
        terms.append((1.0 + r) ** (1.0 - gamma))
    return (365.0 / (1.0 - gamma)) * math.log(sum(terms) / len(terms))
