# Twenty years of US industries: growth, crashes and correlation

[![CI](https://github.com/piotr-druzdzel/Data-Analysis-Stock-Prices/actions/workflows/ci.yml/badge.svg)](https://github.com/piotr-druzdzel/Data-Analysis-Stock-Prices/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)

How did banks, software, computers, pharmaceuticals, cars and aircraft fare on the US stock market from 2006 to 2025, how deep did each fall in each bear market, and what happens to the ties between industries when the market crashes? One [notebook](market_study.ipynb), twenty years of daily returns, five charts.

![Six small charts of what one dollar became from 2006 to 2025, one per industry, each with the whole US market in grey: software ends highest, banks lowest and far below the market.](images/growth.png)

## In short

- **One dollar in the whole US market became $8.29** over 2006–2025: 11.2% a year, dividends reinvested. In software it became $16.23 (15.0% a year), in banks only $3.49 (6.5% a year). The banks' deepest fall, −81% from their 2007 high, took 9.8 years to make good.
- **Pharmaceuticals lost least in all four bear markets**: −30%, −15%, −23% and −5%, against the market's −55%, −20%, −34% and −26%. Over the twenty years they still matched the market's return, 11.3% a year against 11.2%, with less volatility, 17.7% against 19.7%.
- **Each crash had its own victims**: autos (−80%) and banks (−79%) in 2007–09, aircraft (−58%) in 2020, autos (−44%) and software (−42%) in 2021–22.
- **Volatility comes in bursts.** The market's volatility ranged from 7% in 2017 to 40% in 2008. Over a rolling quarter it peaked at 71% in December 2008 and 62% in May 2020, against a median of 14%.
- **In a crash, industries move together, and mixing them helps least.** The average correlation between 49 industries was 0.58 outside bear markets, 0.73 in 2007–09 and 0.82 in the 2020 crash. An equal mix of all 49 had 0.76 of the volatility of the average industry outside bear markets, and 0.90 in the 2020 crash.

## 1. Growth: software doubled the market, banks ended with less than half of it

The chart at the top shows what one dollar became in each industry, with the whole market in grey. Software ended with about twice the market's value, $16.23 against $8.29. Computers ($10.49), aircraft and autos also beat the market, and pharmaceuticals kept pace with it. Banks, at $3.49, never made up for 2008.

Autos are a special case. The portfolio is value-weighted, and since 2020 it has been driven mostly by one company, Tesla, by far the largest carmaker by market value. One dollar in autos became only $2.19 over 2006–2019, then grew 5.7-fold in 2020–2025.

![Scatter plot of the 49 industries, volatility against return: the six industries of the study and the market are highlighted; coal sits alone at the bottom right with the highest volatility and a loss.](images/risk-return.png)

More volatile industries were not paid for it. Across all 49 industries the correlation between volatility and return is −0.40. Much of that comes from coal, the most volatile industry (53% a year) and the only one that lost money (−4.6% a year). The rank correlation, which one extreme industry cannot drive, is −0.21. Either way, in this period there is no sign of a reward for volatility.

## 2. Bear markets: pharmaceuticals held up best every time

![Heatmap of the loss of each industry in each of the four bear markets: pharmaceuticals lose least in every column; autos and banks lose most in 2007–09, aircraft in 2020, autos and software in 2021–22.](images/bear-markets.png)

A bear market here is a fall of the whole market by more than 20% from its previous high, measured on total returns. The period holds four: 2007–09, 2018, 2020 and 2021–22, with market returns of −55%, −20%, −34% and −26% from peak to trough. The fall of spring 2025 stopped at −19.5%, just short of the definition. Every industry is measured over the same days, from the market's peak to its trough.

Pharmaceuticals lost least every time: people keep buying medicines in a recession. Which industry lost most depended on the cause of the crash: autos (−80%) and banks (−79%) at the centre of the 2007–09 credit crisis, aircraft (−58%) when air travel stopped in 2020, autos (−44%) and software (−42%) when interest rates rose in 2021–22: industries valued on profits far in the future suffer most when rates rise.

Each industry's deepest fall of the twenty years, from its own peak, and when it first closed above that peak again:

| Industry | Deepest fall | Peak | Trough | Back at the peak |
|:---|---:|:---|:---|:---|
| Banks | −81% | Feb 2007 | Mar 2009 | Dec 2016, 9.8 years after the peak |
| Software | −51% | Oct 2007 | Nov 2008 | Nov 2010, 3.0 years after the peak |
| Computers | −60% | Nov 2007 | Mar 2009 | Nov 2010, 3.0 years after the peak |
| Pharmaceuticals | −32% | May 2007 | Mar 2009 | Jan 2010, 2.7 years after the peak |
| Autos | −81% | Jul 2007 | Mar 2009 | Aug 2013, 6.1 years after the peak |
| Aircraft | −63% | Oct 2007 | Mar 2009 | Apr 2011, 3.6 years after the peak |
| US market | −55% | Oct 2007 | Mar 2009 | Feb 2012, 4.4 years after the peak |

For every industry the deepest fall came in 2007–09. Even aircraft, which lost most in 2020, had fallen further in 2009.

## 3. Volatility comes in bursts

![Heatmap of yearly volatility by industry and year: 2008, 2009 and 2020 are dark for every industry; autos stay dark every year from 2020.](images/volatility.png)

Most years are calm. The market's volatility (the standard deviation of daily returns, scaled to a year) ranged from 7% in 2017 to 40% in 2008 and 34% in 2020. Measured over a rolling quarter of 63 trading days, it peaked at 71% in December 2008 and 62% in May 2020, against a median of 14%. The cells that break the pattern are industry stories: banks and autos in 2008–09, aircraft in 2020, and autos in every year since 2020, as Tesla came to dominate the portfolio.

## 4. In a crash, industries move together

![Line chart of the average correlation between 49 industries over a rolling quarter, 2006 to 2025, with the four bear markets shaded: it jumps in 2008 and 2020, stays near its usual level in 2018 and 2022, and peaks in 2011.](images/correlation.png)

The line is the average correlation between the daily returns of every pair of the 49 industries over a rolling quarter. At 1 all industries would move in lockstep; at 0, independently.

- **The crashes of 2007–09 and 2020 were broad.** The average correlation was 0.73 and 0.82, against 0.58 outside bear markets.
- **The bear markets of 2018 and 2021–22 were not.** Both came with rising interest rates, which hurt some industries far more than others, and the average correlation stayed where it was: 0.57 and 0.58.
- **The 2020 jump is more than noise.** The crash lasted only 23 trading days, and a correlation measured on a few weeks is noisy. But only 3.5% of all windows of the same length outside bear markets reach its level. The 2007–09 level is less exceptional (13.9% of calm windows of the same length reach it), because correlation stayed high for years after the crisis. The highest value of the twenty years, 0.87, in September 2011, came during the euro crisis, while the market was still below its 2007 high.
- **Among the six industries of this study** the average correlation rose in every bear market: from 0.58 outside them to 0.79, 0.72, 0.86 and 0.64.

What that means for a mix of industries: outside bear markets, an equal mix of the 49 industries had 0.76 of the volatility of the average industry. In the 2020 crash it had 0.90. Spreading across industries reduced volatility least exactly when the market fell hardest.

## Method

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 260, "minNodeWidth": 50, "rankSpacing": 30, "nodeSpacing": 30, "diagramPadding": 10}}}%%
flowchart LR
    A["Kenneth R. French<br/>Data Library<br/>49 industry portfolios<br/>and the market,<br/>daily total returns"] --> B["data/<br/>SHA-256 recorded,<br/>not committed<br/>2006-01-03 to 2025-12-31<br/>5,031 trading days"]
    B --> D["growth, volatility,<br/>bear markets,<br/>deepest falls"]
    B --> E["average correlation:<br/>rolling, per bear<br/>market, noise check"]
    D & E --> F["images/*.png"]
    D & E --> G["results/<br/>summary.json"]
    G -->|"a test<br/>compares"| H["this<br/>README"]
    H ~~~ pad["...................."]:::pad
    classDef pad fill:none,stroke:none,color:transparent
```

| | |
|:---|:---|
| Data | Daily value-weighted returns of the 49 industry portfolios, and the market's return (`Mkt-RF + RF`): all NYSE, AMEX and NASDAQ stocks, dividends included, delisted companies included |
| Period | 3 January 2006 to 31 December 2025, 5,031 trading days, fixed so the results do not move as the library adds months |
| Bear market | A fall of the market's total return of more than 20% from its previous high, measured from the peak to the lowest close before the market regained that high |
| Volatility | Standard deviation of daily returns, times the square root of 252 |
| Correlation | Mean of the correlations of daily returns over all pairs of industries |
| Noise check | Each bear market's average correlation, compared with every window of the same length that lies outside the bear markets |
| Reproducibility | The downloaded files are identified by their SHA-256 and CRSP release, the analysed returns by a fingerprint; the notebook says when a new download differs. Dependencies are locked in `uv.lock` |

## Limits

- **Not a forecast and not advice.** Twenty years is one history. Which industry did best, and how volatility related to return, are facts about 2006–2025.
- **Industries, not single companies.** A portfolio averages many companies, weighted by market value. A single bank or carmaker can do much better or much worse, and a few giants dominate some portfolios: Tesla in autos, Apple in computers.
- **Why correlation rises.** When the whole market swings hard, every industry's returns are dominated by that common swing, and the measured correlation rises even if the ties between industries have not changed (Forbes and Rigobon, 2002). This analysis does not separate the two.
- **Costs, taxes and inflation.** Returns are before costs and taxes, and in nominal dollars, not adjusted for inflation.
- **Industry labels.** Industries follow SIC codes, which predate the internet economy. Amazon's code, for instance, is that of a mail-order retailer, so it is not in software.

## Data

- **Source:** the [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), files "49 Industry Portfolios [Daily]" (the value-weighted table) and "Fama/French 3 Factors [Daily]" (the market). The portfolios are built from CRSP data; each June every stock is assigned to an industry by its four-digit SIC code ([industry definitions](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_49_ind_port.html)).
- **Version behind the numbers:** CRSP release 202610, downloaded on 2026-12-25. The checksums of both files are in [`results/summary.json`](results/summary.json).
- **Terms**, as stated on the library's page:

  > Gene Fama and I provide the data on this site for our academic colleagues. Since it is available, we allow others to use it as academics would, to produce summary statistics, charts, and figures. We do not allow redistribution of the data in any form, including in software that is distributed. You may use the data if your use is consistent with these guidelines. Please be forewarned that this permission may be rescinded in the future.

  The repository therefore contains no data. The notebook downloads the two files into `data/`, which git ignores, and the notebook and this README show only summary statistics and charts.
- **Why industries and not single stocks:** Yahoo's terms forbid collecting data from its services by automated means without its prior permission, and Stooq now blocks automated downloads. The library allows the use made here, and its portfolios include companies that were later delisted, so the results are free of survivorship bias.
- **Reference:** Kenneth R. French, Data Library, "49 Industry Portfolios [Daily]" and "Fama/French 3 Factors [Daily]", CRSP release 202610. The library asks for no particular citation.
- **Forbes, K. J. and Rigobon, R. (2002).** No contagion, only interdependence: measuring stock market comovements. *The Journal of Finance*, 57(5), 2223–2261.

## Run it

You need [uv](https://docs.astral.sh/uv/).

```bash
make setup        # uv sync --locked
make notebook     # downloads the data on the first run, then runs in a few seconds and rewrites images/ and results/
make ci           # lint (the notebook included), types and tests
```

Every chart and every number in this README is written by the notebook. The CI runs the lint, the type check and the tests, which use synthetic data and the committed `results/summary.json`. It does not run the notebook: that would download the data on every push, and the library adds a month every month. The notebook is committed with its outputs instead.

## Project structure

```
market_study.ipynb           the analysis
src/marketstudy/data.py      download, checksum and parsing of the library's files
src/marketstudy/metrics.py   growth, yearly return and volatility, bear markets, deepest falls, correlation
tests/                       tests of the helpers on synthetic data, and of the numbers quoted here
images/                      the charts above, written by the notebook
results/summary.json         the quoted numbers and the identity of the data behind them
data/                        the downloaded files (created by the notebook, not committed)
```

## License

The code is available under the MIT licence, see [`LICENSE`](LICENSE). The data are not covered by it and are not part of the repository: the notebook downloads them from the Kenneth R. French Data Library, whose terms are quoted under [Data](#data). The charts and statistics in this repository are summaries derived from those data.
