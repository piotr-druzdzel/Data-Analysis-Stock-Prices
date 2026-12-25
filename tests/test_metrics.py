from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from marketstudy import (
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


def daily(values: list[float], start: str = "2020-01-01") -> pd.Series:
    """A series of daily returns on consecutive business days."""
    return pd.Series(values, index=pd.bdate_range(start, periods=len(values)), dtype=float)


def random_returns(rows: int = 300, columns: int = 4, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        rng.normal(0, 0.01, size=(rows, columns)),
        index=pd.bdate_range("2020-01-01", periods=rows),
        columns=[f"p{i}" for i in range(columns)],
    )


def test_growth_compounds_the_daily_returns() -> None:
    returns = daily([0.10, -0.50, 1.00, 0.10]).to_frame("a")

    assert growth(returns)["a"].tolist() == pytest.approx([1.1, 0.55, 1.1, 1.21])


def test_a_loss_on_the_first_day_is_a_fall_from_the_starting_value() -> None:
    returns = daily([-0.10, 0.05]).to_frame("a")

    table = max_drawdowns(returns)

    assert table.loc["a", "depth"] == pytest.approx(-0.10)
    assert table.loc["a", "peak"] == returns.index[0] - pd.Timedelta(days=1)
    assert table.loc["a", "trough"] == returns.index[0]


def test_annualised_return_and_volatility_of_known_series() -> None:
    returns = pd.DataFrame({"steady": [0.001] * 252, "flat": [0.0] * 252})

    assert annualised_return(returns)["steady"] == pytest.approx(1.001**252 - 1)
    assert annualised_return(returns)["flat"] == 0.0
    alternating = pd.DataFrame({"a": [0.01, -0.01] * 126})
    assert annualised_volatility(alternating)["a"] == pytest.approx(
        alternating["a"].std() * np.sqrt(252)
    )


def test_annualised_return_counts_two_years_of_data_as_two_years() -> None:
    returns = pd.DataFrame({"a": [0.0] * 503 + [0.21]})  # +21% over 504 days

    assert annualised_return(returns)["a"] == pytest.approx(0.1)


def test_yearly_volatility_has_one_row_per_calendar_year() -> None:
    index = pd.bdate_range("2019-12-20", "2020-01-10")  # 8 business days in each year
    returns = pd.DataFrame({"a": [0.0] * 8 + [0.01, -0.01] * 4}, index=index)

    table = yearly_volatility(returns)

    assert table.index.tolist() == [2019, 2020]
    assert table["a"].tolist()[0] == 0.0
    assert table["a"].tolist()[1] > 0.1


def test_bear_markets_finds_each_fall_beyond_the_threshold_with_its_recovery() -> None:
    # Up to 1.0 -> falls 30% -> recovers above the old high -> falls 10% -> new high
    # -> falls 50% and does not recover by the end.
    returns = daily([0.0, -0.10, -0.2222222, 0.5, 0.0, -0.10, 0.2, 0.0, -0.5, 0.1])

    episodes = bear_markets(returns, threshold=-0.20)

    assert len(episodes) == 2
    first, last = episodes.iloc[0], episodes.iloc[1]
    assert first["depth"] == pytest.approx(-0.30, abs=1e-6)
    assert first["peak"] == returns.index[0]
    assert first["trough"] == returns.index[2]
    assert first["recovery"] == returns.index[3]
    assert last["depth"] == pytest.approx(-0.5)
    assert last["peak"] == returns.index[7]
    assert pd.isna(last["recovery"])
    assert episodes.index.tolist() == ["2020", "2020"]


def test_bear_markets_are_named_after_the_years_they_span() -> None:
    returns = daily([-0.1, -0.3, 0.6], start="2007-12-31")  # trough on 1 January 2008

    episodes = bear_markets(returns)

    assert episodes.index.tolist() == ["2007\N{EN DASH}08"]
    with pytest.raises(ValueError, match="threshold"):
        bear_markets(returns, threshold=0.2)


def test_max_drawdowns_reports_the_deepest_fall_of_each_portfolio() -> None:
    returns = pd.DataFrame(
        {
            "a": [0.1, -0.2, 0.3, -0.4, 0.1],
            "never_down": [0.01, 0.0, 0.02, 0.01, 0.0],
        },
        index=pd.bdate_range("2021-01-01", periods=5),
    )

    table = max_drawdowns(returns)

    assert table.loc["a", "depth"] == pytest.approx(-0.4)
    assert table.loc["a", "peak"] == returns.index[2]
    assert table.loc["a", "trough"] == returns.index[3]
    assert pd.isna(table.loc["a", "recovery"])
    assert table.loc["never_down", "depth"] == 0.0


def test_episode_returns_compound_the_days_after_the_peak_up_to_the_trough() -> None:
    returns = pd.DataFrame(
        {"market": [0.0, -0.25, -0.2, 0.7], "other": [0.5, -0.1, 0.0, 0.0]},
        index=pd.bdate_range("2022-01-03", periods=4),
    )
    episodes = bear_markets(returns["market"])

    table = episode_returns(returns, episodes)

    assert table.columns.tolist() == ["2022"]
    assert table.loc["market", "2022"] == pytest.approx(-0.4)
    assert table.loc["other", "2022"] == pytest.approx(-0.1)  # its gain on the peak day is out
    assert in_episodes(returns.index, episodes).tolist() == [False, True, True, False]


def test_average_correlation_is_the_mean_of_the_off_diagonal_entries() -> None:
    returns = random_returns()
    matrix = returns.corr().to_numpy()
    off_diagonal = matrix[~np.eye(len(matrix), dtype=bool)]

    assert average_correlation(returns) == pytest.approx(off_diagonal.mean())
    identical = pd.DataFrame({"a": returns["p0"], "b": returns["p0"] * 2})
    assert average_correlation(identical) == pytest.approx(1.0)


def test_average_correlation_rejects_gaps_and_single_columns() -> None:
    returns = random_returns(rows=10, columns=2)
    with pytest.raises(ValueError, match="two columns"):
        average_correlation(returns[["p0"]])
    returns.iloc[3, 1] = np.nan
    with pytest.raises(ValueError, match="missing"):
        average_correlation(returns)


def test_rolling_average_correlation_matches_the_full_calculation_on_each_window() -> None:
    returns = random_returns(rows=80)

    rolling = rolling_average_correlation(returns, window=30)

    assert len(rolling) == 80 - 30 + 1
    assert rolling.index[0] == returns.index[29]
    assert rolling.iloc[0] == pytest.approx(average_correlation(returns.iloc[:30]))
    assert rolling.iloc[-1] == pytest.approx(average_correlation(returns.iloc[-30:]))


def test_diversification_ratio_is_one_for_identical_and_one_over_root_n_for_independent() -> None:
    returns = random_returns(rows=200_000, columns=4, seed=1)

    assert diversification_ratio(returns) == pytest.approx(0.5, abs=0.01)
    same = pd.concat([returns["p0"]] * 3, axis=1, keys=["a", "b", "c"])
    assert diversification_ratio(same) == pytest.approx(1.0)
