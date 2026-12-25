"""Small, tested building blocks for the notebook.

Everything works on daily simple returns (0.01 = +1%), one column per portfolio, with a
DatetimeIndex. Wealth starts at 1 the day before the first return.
"""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def growth(returns: pd.DataFrame) -> pd.DataFrame:
    """What 1 dollar invested before the first day is worth after each day."""
    wealth: pd.DataFrame = (1 + returns).cumprod()
    return wealth


def annualised_return(returns: pd.DataFrame, periods_per_year: int = TRADING_DAYS) -> pd.Series:
    """Compound annual growth rate: the constant yearly return with the same end result."""
    total = (1 + returns).prod()
    years = returns.count() / periods_per_year
    rate: pd.Series = total ** (1 / years) - 1
    return rate


def annualised_volatility(returns: pd.DataFrame, periods_per_year: int = TRADING_DAYS) -> pd.Series:
    """Standard deviation of daily returns, scaled to a year by the square root of time."""
    volatility: pd.Series = returns.std() * np.sqrt(periods_per_year)
    return volatility


def yearly_volatility(returns: pd.DataFrame, periods_per_year: int = TRADING_DAYS) -> pd.DataFrame:
    """Annualised volatility within each calendar year: one row per year."""
    index = pd.DatetimeIndex(returns.index)
    by_year: pd.DataFrame = returns.groupby(index.year).std() * np.sqrt(periods_per_year)
    by_year.index.name = "year"
    return by_year


def _underwater_periods(
    returns: pd.Series,
) -> Iterator[tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp | None, float]]:
    """Every stretch below a previous high: (peak, trough, recovery or None, depth).

    The recovery is the first day back at or above the peak. A stretch that has not
    recovered by the end of the data has no recovery date.
    """
    if returns.isna().any():
        raise ValueError("returns contain missing values")
    index = pd.DatetimeIndex(returns.index)
    start = index[0] - pd.Timedelta(days=1)  # wealth is 1 before the first return
    wealth = (1 + returns.to_numpy(dtype=float)).cumprod()

    peak_date, peak = start, 1.0
    trough_date, trough = start, 1.0
    for date, value in zip(index, wealth, strict=True):
        if value >= peak:
            if trough < peak:
                yield peak_date, trough_date, date, trough / peak - 1
            peak_date, peak = date, value
            trough_date, trough = date, value
        elif value < trough:
            trough_date, trough = date, value
    if trough < peak:
        yield peak_date, trough_date, None, trough / peak - 1


def _label(peak: pd.Timestamp, trough: pd.Timestamp) -> str:
    """A short name for an episode: "2020", or "2007-09" (en dash) when it spans years."""
    if peak.year == trough.year:
        return str(peak.year)
    return f"{peak.year}\N{EN DASH}{trough.year % 100:02d}"


def bear_markets(returns: pd.Series, threshold: float = -0.20) -> pd.DataFrame:
    """The episodes in which a portfolio fell by more than ``threshold`` from a high.

    One row per episode, named after its years: the peak, the trough (the lowest close
    before the portfolio got back to its peak), the recovery date (NaT if not yet) and the
    depth. A fall of 20% from a high is the usual definition of a bear market.
    """
    if not -1 < threshold < 0:
        raise ValueError("threshold must be a loss between -1 and 0, e.g. -0.20")
    periods = [period for period in _underwater_periods(returns) if period[3] <= threshold]
    episodes = pd.DataFrame(
        [
            {"peak": peak, "trough": trough, "recovery": recovery, "depth": depth}
            for peak, trough, recovery, depth in periods
        ],
        columns=["peak", "trough", "recovery", "depth"],
        index=[_label(peak, trough) for peak, trough, _, _ in periods],
    )
    episodes["recovery"] = pd.to_datetime(episodes["recovery"])
    return episodes


def max_drawdowns(returns: pd.DataFrame) -> pd.DataFrame:
    """Per portfolio, its deepest fall: depth, peak, trough and recovery date (NaT if not yet)."""
    rows = {}
    for name in returns.columns:
        periods = list(_underwater_periods(returns[name]))
        if not periods:  # never below a previous high
            rows[name] = {"depth": 0.0, "peak": pd.NaT, "trough": pd.NaT, "recovery": pd.NaT}
            continue
        peak, trough, recovery, depth = min(periods, key=lambda period: period[3])
        rows[name] = {"depth": depth, "peak": peak, "trough": trough, "recovery": recovery}
    table = pd.DataFrame.from_dict(rows, orient="index")
    table["recovery"] = pd.to_datetime(table["recovery"])
    return table


def _falls(
    index: pd.Index, episodes: pd.DataFrame
) -> Iterator[tuple[str, np.ndarray[tuple[int], np.dtype[np.bool_]]]]:
    """Per episode, its name and a mask of the days after its peak up to its trough."""
    days = pd.DatetimeIndex(index).to_numpy()
    bounds = zip(episodes.index, episodes["peak"], episodes["trough"], strict=True)
    for label, peak, trough in bounds:
        start = pd.Timestamp(peak).to_datetime64()
        end = pd.Timestamp(trough).to_datetime64()
        yield str(label), (days > start) & (days <= end)


def in_episodes(index: pd.Index, episodes: pd.DataFrame) -> pd.Series:
    """True for the days after an episode's peak, up to and including its trough."""
    inside = np.zeros(len(index), dtype=bool)
    for _, mask in _falls(index, episodes):
        inside |= mask
    return pd.Series(inside, index=index)


def episode_returns(returns: pd.DataFrame, episodes: pd.DataFrame) -> pd.DataFrame:
    """Each portfolio's total return from each episode's peak to its trough.

    One row per portfolio, one column per episode.
    """
    columns = {
        label: (1 + returns.loc[mask]).prod() - 1 for label, mask in _falls(returns.index, episodes)
    }
    return pd.DataFrame(columns, index=returns.columns)


def average_correlation(returns: pd.DataFrame) -> float:
    """The mean correlation over all pairs of columns (the diagonal of ones left out)."""
    if returns.shape[1] < 2:
        raise ValueError("need at least two columns")
    if returns.isna().to_numpy().any():
        raise ValueError("returns contain missing values")
    matrix = np.corrcoef(returns.to_numpy(dtype=float), rowvar=False)
    k = matrix.shape[0]
    return float((matrix.sum() - k) / (k * (k - 1)))


def rolling_average_correlation(returns: pd.DataFrame, window: int) -> pd.Series:
    """:func:`average_correlation` over a trailing window of ``window`` days, day by day."""
    if window < 3:
        raise ValueError("window must be at least 3 days")
    if returns.isna().to_numpy().any():
        raise ValueError("returns contain missing values")
    values = returns.to_numpy(dtype=float)
    k = values.shape[1]
    averages = [
        (np.corrcoef(values[end - window : end], rowvar=False).sum() - k) / (k * (k - 1))
        for end in range(window, len(values) + 1)
    ]
    return pd.Series(averages, index=returns.index[window - 1 :], name="average correlation")


def diversification_ratio(returns: pd.DataFrame) -> float:
    """Volatility of an equal mix of the columns, rebalanced daily, over their average volatility.

    1 means mixing removes no volatility at all (perfect correlation); for n independent
    columns of equal volatility it is 1/sqrt(n).
    """
    mix = returns.mean(axis=1)
    return float(mix.std() / returns.std().mean())
