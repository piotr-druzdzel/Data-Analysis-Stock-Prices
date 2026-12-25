"""Helpers for a study of US industry returns: data from the Kenneth R. French Data Library."""

from marketstudy.data import crsp_vintage, fetch, fingerprint, read_returns, sha256
from marketstudy.metrics import (
    annualised_return,
    annualised_volatility,
    average_correlation,
    bear_markets,
    diversification_ratio,
    episode_returns,
    growth,
    in_episodes,
    max_drawdowns,
    rolling_average_correlation,
    yearly_volatility,
)

__all__ = [
    "annualised_return",
    "annualised_volatility",
    "average_correlation",
    "bear_markets",
    "crsp_vintage",
    "diversification_ratio",
    "episode_returns",
    "fetch",
    "fingerprint",
    "growth",
    "in_episodes",
    "max_drawdowns",
    "read_returns",
    "rolling_average_correlation",
    "sha256",
    "yearly_volatility",
]
