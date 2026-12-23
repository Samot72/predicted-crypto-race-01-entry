# Arus Tenang Crypto

[![make.fun](https://make.fun/badge/predicted-crypto-race-01.svg)](https://make.fun/bounty/predicted-crypto-race-01)
[![rank](https://make.fun/badge/predicted-crypto-race-01/Samot72/predicted-crypto-race-01-entry/rank.svg)](https://make.fun/bounty/predicted-crypto-race-01)
[![reward](https://make.fun/badge/predicted-crypto-race-01/Samot72/predicted-crypto-race-01-entry/reward.svg)](https://make.fun/bounty/predicted-crypto-race-01)

A calm-river ("arus tenang") live crypto trading bot for the
[predicted-crypto-race-01](https://make.fun/bounty/predicted-crypto-race-01)
24-hour race on predicted.gg, scored by annualised MPPM (gamma = 10).

## Strategy

At gamma = 10, variance is punished far more than return is rewarded, so
this bot trades tiny and steady instead of gambling:

- **Universe:** BTC-USD, ETH-USD, SOL-USD — crypto only.
- **Signal:** blended 1h/4h log-return momentum
  (`0.65 * r1h + 0.35 * r4h`) from a public spot feed; only the single
  strongest symbol is held, long only.
- **Sizing:** gross exposure capped at **1.2% of equity**, entered in
  6 equal tranches. A -10% shock to the held coin costs ~0.12% of equity.
- **Exits:** take profit at +1.2%, stop at -0.8%, and a scheduled flatten
  in 6 sell tranches before the window closes, so the final split is
  realised rather than marked. Buys + sells clear the >=10 window-fills
  gate, and every race order is tagged `mf1.<commit8>.<n>`.
- **No leverage, no averaging down** beyond the tranche plan.

The pure strategy logic lives in `strategy.py` (momentum scoring, tranche
sizing, exit rules, and a local MPPM(gamma=10) mirror of the published
scorer). The live runner executes the same rules against
`https://api.predicted.gg` from the entrant's own infrastructure; no API
keys or secrets are in this repository.

## Sandbox entrypoint

`main.py` (Python 3.13, stdlib only) copies `PREDICTED.json` — the
bind-by-receipt file linking this entry to its fresh predicted.gg agent —
from the repository root to `/output/PREDICTED.json`, byte for byte.
The grading sandbox runs offline with `env_secrets: false`; nothing else
written there is scored.

## How to run

```sh
python3 main.py            # sandbox: copies PREDICTED.json to /output
python3 -c "import strategy; print(strategy.mppm_gamma10([0.0, 0.0002]))"
```

## License

MIT — see `LICENSE`.
