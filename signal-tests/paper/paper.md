---
title: "Testing Trading Signals Under Pre-Registered Rules: A Framework and Evidence from Eleven Strategies"
author: "Yasanji Ratnaike`\\\\`{=latex} Independent researcher, London, United Kingdom"
date: "Working paper, October 2026"
geometry: margin=2.4cm
fontsize: 10.5pt
mainfont: "DejaVu Serif"
linestretch: 1.15
header-includes:
  - \usepackage{booktabs}
  - \usepackage{float}
  - \floatplacement{figure}{H}
  - \usepackage{caption}
  - \captionsetup[figure]{labelformat=empty}
  - \captionsetup[table]{labelformat=empty,font=bf,justification=raggedright,singlelinecheck=false}
---

**Abstract.** Backtests of trading strategies tend to overstate performance, because researchers typically try many variations, report the one that worked and rarely check where its returns come from. This paper combines established tools for limiting that problem into a single testing framework and applies it in full to eleven well-known signals in European equities and global futures, with the rules for each test fixed before it was run and separate development, crisis and hold-out periods. Only trend following across futures markets made money in every period, with a Sharpe ratio of 0.80 in development and 0.77 in the hold-out, and once every signal tried is counted even that evidence is borderline. Part of the apparent performance of other signals came from exposure to known factors, and a power analysis shows that tests of this length could rarely have confirmed a premium of realistic size. The results indicate how far the verdict on a strategy depends on the discipline with which it is tested, and the framework can be applied to any systematic signal.

**Keywords:** pairs trading; statistical arbitrage; factor investing; trend following; backtest overfitting; deflated Sharpe ratio; point-in-time data

**JEL classification:** G11, G12, G14, C58

## 1. Introduction

The published record of systematic trading strategies is affected by a known problem. A researcher who tries many variations of a strategy, and reports the one that performed best, will tend to report a result that owes much to chance. Harvey, Liu and Zhu (2016) argue that, given the number of factors tested in the literature, a new factor should clear a t-statistic of about 3, compared with the conventional 2. Bailey and López de Prado (2014) show how a strategy's Sharpe ratio can be deflated to account for the number of trials behind it. The problem also applies to practitioners, who rarely record how many variations they tried before settling on one.

This paper applies a protocol of the kind set out by Arnott, Harvey and Markowitz (2019) to eleven well-known signals in European equities and global futures. The rules for each signal were written down and dated before it was run. The signals were developed on one decade, 2013 to 2022. Those that qualified were then tested on years they had not seen, 2008 to 2012, and the one that survived was run once on 2023 to 2026, a period held back until the end. The signals span the main style premia of momentum, defensive, value and carry (Asness, Moskowitz and Pedersen, 2013), and Appendix A specifies each one.

Neither the strategies nor the statistical tools are new. Strategies of this kind have been traded by practitioners for decades, many of them since the 1990s or earlier (Gatev, Goetzmann and Rouwenhorst, 2006; Hurst, Ooi and Pedersen, 2017). The one that survives here, trend following across futures markets, is among the best documented in the literature (Moskowitz, Ooi and Pedersen, 2012). The contribution lies in the approach: the paper combines established tools into one framework, applies it in full and reports what it revealed. That includes the number of false positives, the share of returns that came from exposure to the market or to known factors, the limited power of tests of this length, and the effect of implementation errors on the conclusions. The results on individual signals serve mainly to illustrate the framework, which Section 3 and Table 3 set out.

The findings are largely negative. Only trend across futures markets made money in every period tested, and once every signal tried is counted, even that evidence is borderline.

The rest of the paper is organised as follows. Section 2 reviews the related literature, Section 3 sets out the testing framework, Section 4 describes the data and Section 5 the method. Section 6 reports the results, Section 7 corrects them for multiple testing and assesses statistical power, Section 8 applies stress tests, and Section 9 covers timing and implementation. Section 10 sets out the limitations and Section 11 concludes.

## 2. Related literature

**The signals.** Each signal tested here has a long record in the literature. Table 1 summarises the main prior evidence for each, and Appendix A specifies how each is constructed here. Pair selection follows the cointegration framework of Engle and Granger (1987).

| Signal | What the literature finds | Reported risk-adjusted return | Sample | Main studies |
|:-------------|:------------------------|:--------------|:--------------------|:--------------------|
| Futures trend | Profitable across many futures markets, with good performance in crises | Positive, significant | 58 futures and forwards, 1985–2009; 67 markets, 1880–2016 | Moskowitz, Ooi and Pedersen (2012); Hurst, Ooi and Pedersen (2017) |
| Low volatility | Low-volatility and low-beta stocks earn more per unit of risk | Positive, significant | US stocks, 1968–2008; US stocks from 1926, plus international equities and other asset classes | Baker, Bradley and Wurgler (2011); Frazzini and Pedersen (2014) |
| Momentum | Documented across many asset classes, and prone to crashes | Positive, significant | Eight markets and asset classes, 1972–2011; US stocks, 1927–2013 | Asness, Moskowitz and Pedersen (2013); Daniel and Moskowitz (2016) |
| Industry momentum | Documented separately from momentum within industries | Positive, significant | US stocks, 1963–1995 | Moskowitz and Grinblatt (1999) |
| Carry (currencies, bonds) | Documented across many asset classes | Positive, significant | Equities, bonds, currencies, commodities, Treasuries, credit and options; over 20 years in each | Koijen, Moskowitz, Pedersen and Vrugt (2018) |
| Short-term reversal | Statistical-arbitrage returns in the US fell after the early 2000s | Positive, declining over time | US stocks, 1997–2007 | Avellaneda and Lee (2010) |
| Pairs | Excess returns in US equities that declined over time | Positive, declining over time | US stocks, 1962–2002; 1962–2009 | Gatev, Goetzmann and Rouwenhorst (2006); Do and Faff (2010) |
| Value proxies (equities, futures) | Value documented across many asset classes | Positive, significant | Eight markets and asset classes, 1972–2011 | Asness, Moskowitz and Pedersen (2013) |
| Short interest | Heavily shorted stocks are costly to borrow | Not reported in the study cited | US stock lending, 2000–2001 | D'Avolio (2002) |
| Volatility-managed index | Raises Sharpe ratios, but not reliably in real time | Positive in-sample; not reliable in real time | Nine US equity factors and currency carry; 103 US equity strategies | Moreira and Muir (2017); Cederburg, O'Doherty, Wang and Yan (2020) |

Table: Table 1. The signals tested and the main prior evidence for each.


Momentum crashes can be reduced by scaling exposure to recent volatility (Barroso and Santa-Clara, 2015), and every signal here is scaled in this way (Section 5).

**Backtest overfitting and replication.** A second literature asks how far published and backtested results can be trusted, and supplies the tools used in this paper. Table 2 summarises the main studies. The evidence on whether published factors survive is mixed: some studies find large declines out of sample, while the largest replication finds that most factors hold up. This paper is smaller than any of these studies, and applies their corrections to a set of signals evaluated under rules fixed in advance.

| Study | Question | Sample | Main finding |
|:--------------------|:----------------------|:------------------|:----------------------------|
| Bailey and López de Prado (2014) | How should a Sharpe ratio be corrected for the number of trials? | Method | The deflated Sharpe ratio: the probability that a Sharpe ratio beats the best of many unskilled trials |
| White (2000); Hansen (2005) | Is the best of many strategies better than chance? | Method | The Reality Check and the test for superior predictive ability |
| Harvey, Liu and Zhu (2016) | How many published factors are false discoveries? | 316 published factors | A new factor should clear a t-statistic of about 3, not 2 |
| Arnott, Harvey and Markowitz (2019) | How should backtests be conducted? | Protocol | Researchers should expect most tests to fail, and be judged on their method |
| Suhonen, Lennkh and Perez (2017) | Do bank strategies match their backtests? | 215 alternative beta strategies | Median Sharpe ratio fell from 1.20 in backtests to 0.31 live |
| McLean and Pontiff (2016) | Do anomalies survive publication? | 97 US anomalies | Returns fall by about a quarter out of sample and by more than half after publication |
| Jensen, Kelly and Pedersen (2023) | Do published factors replicate? | 153 factors in 93 countries | Most factors replicate, under a Bayesian approach |

Table: Table 2. Studies on backtest overfitting and replication.


## 3. The testing framework

The framework is a sequence of checks that every signal passes through in the same order. Each step guards against a particular way in which a backtest can mislead, and each carries a decision rule that was written down before any test was run. Table 3 sets out the steps, and Figure 1 shows how the eleven signals moved through them. Sections 6 to 9 report the results step by step, and the last column of Table 3 summarises what each step showed.

Three principles run through it. Decisions are made by rules fixed in advance, so that a result cannot shape the test that produced it. A signal has to make money in more than one market regime and on data it has not seen. And a result is not accepted until it has been corrected for the number of signals tried, attributed to known sources of return and checked for errors in the data and the code. A few steps, such as the stress tests, describe how a surviving signal behaves without changing the selection, and Table 3 marks these.

| Step | Guards against | Rule applied | What it showed | Sec. |
|:---------------|:--------------|:---------------------------|:---------------------------|:------|
| 1. Rules fixed and dated in advance | Tuning a rule after seeing its result | Rules, period and pass mark written and dated before each run; nothing retuned afterwards | A contrarian positioning rule, promising on the period that suggested it, failed on 2010–2018 | 5, 9.1 |
| 2. Development test | A signal passing by chance in one sample | Positive after costs, t-statistic above 2, positive in both halves of 2013–2022 | Two of ten long–short signals passed: trend and low volatility | 6.1 |
| 3. Combination rule | Discarding weak signals that could add value together | Enters the combined book if positive in both halves, whether or not it passes step 2 | Momentum entered as a weak signal without passing step 2 | 5, 6.1 |
| 4. Crisis-years check | A result that holds in only one market regime | Run unchanged on 2008–2012; removed if it loses money | Low volatility and momentum lost money and were removed; trend gained about 4% | 6.2 |
| 5. Single hold-out run | Overfitting to all the data seen | One run of the combined book on 2023–2026; passes if positive after costs | Trend earned a Sharpe ratio of 0.77, against 0.80 in development | 6.5 |
| 6. Factor attribution (D) | Returns from exposures already documented | Regression on six European factors, Newey–West errors | A third of low volatility's return, and all of momentum's, came from known factors | 6.4 |
| 7. Multiple-testing corrections | False positives from testing many signals | Deflated Sharpe ratio for ten, eleven and about 26 trials; block bootstrap; Reality Check and SPA test | Trend moved from a clear pass to borderline: significant under the SPA test, not under the deflated Sharpe ratio | 7 |
| 8. Power assessment (D) | Reading a failure as proof that a premium is absent | Probability of passing, given the true Sharpe ratio and sample length | A true Sharpe ratio of 0.5 would pass a ten-year test only about a third of the time | 7.2 |
| 9. Stress and sensitivity tests (D) | Averages that hide the worst periods | Historical episodes, less favourable assumptions, hypothetical scenarios | Trend gained in three of four sell-offs; one signal could lose over 4% in a week | 8 |
| 10. Rerun on alternative data (D) | Results driven by flaws in the price data | Trend rules rerun unchanged on exchange-traded funds | Trend was stronger in every period, so the futures data understated it | 8.4 |
| 11. Dating data to its publication | Using information before it was available | Every input dated to the day it became public | Dating positioning data to the week it describes flattered a backtest by about 1% a year | 9.1 |
| 12. Plausibility checks | Coding errors that change a conclusion | Intermediate results checked against hard limits, such as no short position above 100% of shares | Four errors were found; one changed a conclusion and one invalidated a test | 9.2 |

Table: Table 3. The testing framework: what each step guards against, the rule applied and what it showed. Steps marked (D) describe a signal's behaviour without deciding whether it survives.


![Figure 1. Each signal's result at each gate of the framework. A signal reaches a gate only if it passed the one before, and empty cells mark gates not reached. Development and hold-out figures are Sharpe ratios after costs at 5% volatility; crisis-years figures are cumulative returns. The volatility-managed index is reported separately in Section 6.3. Source: author's calculations.](fig1.png){width=88%}

### 3.1 A worked example: futures trend

Following one signal through every step shows how the framework works in practice. Trend in 15 futures markets earned a Sharpe ratio of 0.80 over the development decade, with a t-statistic of 2.5 and almost the same Sharpe ratio in each half, so it passed step 2 and entered the combined book under step 3. Run unchanged on the crisis years (step 4), it gained about 4%, while the two equity signals that had joined it lost about 12% each and were removed. Trend was then run once on the hold-out (step 5) and earned a Sharpe ratio of 0.77, a return after costs of 14.7% over the period, which passed the rule fixed in advance.

The later steps qualified that result. Over under four years the hold-out t-statistic was only 1.5, which the power assessment (step 8) would predict. Counting the ten signals tested, the deflated Sharpe ratio was 0.64, short of the 0.95 needed for significance, and it fell to 0.41 when every strategy tried in the wider project was counted, while the SPA test found trend's edge significant at the 5% level by a narrow margin (step 7). The stress tests (step 9) showed gains in three of four sell-offs, and a rerun on exchange-traded funds (step 10) gave a higher Sharpe ratio in every period. The verdict is a signal that survived every gate it could fail, on evidence that remains borderline.

The framework has gaps, which Section 10 sets out. Several of them can be closed by further steps of the same kind, and Section 10.1 lists those that the next version of this paper adds.

## 4. Data

**Equities.** The equity universe is 353 current constituents of the STOXX Europe 600 for which a full price history could be matched on Yahoo Finance, with daily adjusted closes and volumes from 2004 to September 2026, and returns are converted to euros using daily exchange rates. Industries are taken from Yahoo Finance's classification, and a stock is eligible in a given week only if its median daily traded value over the previous three months is at least €5 million. Because current constituents are used throughout, the universe carries survivorship bias, which grows the further back the tests go, as discussed in Section 10.

**Futures.** The futures universe is 15 liquid contracts: the S&P 500 and Nasdaq-100 E-minis; 2-, 10- and 30-year US Treasury futures; WTI crude and natural gas; gold, silver and copper; and the euro, yen, pound, Australian dollar and Canadian dollar. Prices are Yahoo Finance's continuous front-month series from 2004, which are not adjusted for contract rolls.

**Interest rates and positioning.** Three-month interbank rates come from the OECD and US Treasury yields from the US Treasury's daily yield-curve files. Futures positioning comes from the Commodity Futures Trading Commission's Commitments of Traders reports (legacy, futures only) from 2006, which describe positions as of each Tuesday and are published the following Friday.

**Short interest.** Disclosed net short positions above 0.5% of issued shares come from the UK Financial Conduct Authority (October 2012 to July 2026, when the UK moved to anonymised aggregate disclosure) and from France's Autorité des marchés financiers (from November 2012). Both are matched to the equity universe by ISIN, which matched 133 of 142 French and UK names.

## 5. Method

Table 4 sets out the method in brief, and Figure 2 shows the three test periods and the order in which they were run. The paragraphs that follow give the reasons for each choice. Appendix C gives the formulas, and the last column of Table 4 names the class that implements each item in the accompanying code.

| Item | Rule | In the code |
|:----------------|:-------------------------------------------|:------------|
| Development period | 2013–2022, with halves 2013–2017 and 2018–2022 | `PreRegistration` |
| Crisis years | 2008–2012, run only for signals in the combined book | `CrisisCheck` |
| Hold-out | 3 January 2023 to 25 September 2026, run once | `HoldOut` |
| Equity universe | 353 current STOXX Europe 600 constituents; eligible if median daily traded value is at least €5 million; returns in euros | – |
| Futures universe | 15 contracts across equity indices, Treasuries, energy, metals and currencies | – |
| Equity construction | Rank within industry; buy the top fifth and short the bottom fifth, equal-weighted and industry-balanced; hedge to zero market beta | `CrossSectionalSignal` |
| Futures construction | Each market sized to 10% annual volatility | `TrendSignal` |
| Rebalancing | Weekly, trading at the next trading day's close | `Backtest` |
| Trading costs | 3 basis points for equities, 1 for futures | `Backtest` |
| Borrowing fees | 0.45% a year; 2% for the short-interest signal | `Backtest` |
| Volatility scaling | Each signal to 5% a year, using its own volatility over the previous six months | `Backtest` |
| Pass mark | Positive after costs, t-statistic above 2, positive in both halves | `DevelopmentTest` |
| Combination rule | Positive in both halves; removed if it loses money in the crisis years | `CombinationRule` |
| Inference | t-statistics on daily returns, with Newey–West (10 lags) as a check | `stats` |

Table: Table 4. The method at a glance.

![Figure 2. The three test periods and the order in which they were run. Every signal was developed on 2013–2022; only those that qualified were run on 2008–2012; the surviving book was run once on the hold-out.](fig2.png){width=92%}

**Three periods.** Each signal is developed and tested on 2013–2022, and signals that qualify are then run, unchanged, on 2008–2012, years none of them had seen. A third period, 2023–2026, is held back for a single run of the combined book, which is reported in Section 6.5.

**Pre-registration.** For every test, the rules, the period and the pass mark were written down and dated before the test was run, and were not changed afterwards. Where a run exposed an implementation error, the code was corrected so that it did what the written rule said, and the error and its effect are reported in Section 9. No signal was reversed, retuned or re-specified after its result was seen.

**Pass marks and the combination rule.** A signal passes its development test if its return after costs is positive with a t-statistic above 2, and positive in both halves of the decade (2013–2017 and 2018–2022, or 2015–2018 and 2019–2022 for the equity value proxy, whose five-year lookback shortens its sample). Since combining weak signals can be worthwhile, a separate rule, also fixed in advance, governs entry to the combined book: a signal enters if it is positive in both halves of the development decade, whether or not it passes its own test, and is removed if it loses money over the crisis years.

**Construction.** Equity signals are ranked within industries, except industry momentum, which ranks industries. Each week the book buys the top fifth and shorts the bottom fifth, equal-weighted, with each industry balanced, and the whole position is hedged to zero market beta estimated over the previous year. Futures signals size each market to 10% annual volatility, and trades are placed at the next trading day's close. Pairs follow a design developed in the author's earlier tests, whose code and dated specifications are in the repository: same-industry, same-currency pairs, re-selected quarterly on two-year cointegration tests, with a 90-day rolling mean for the spread and positions sized by equal risk contribution (Maillard, Roncalli and Teïletche, 2010).

**Costs and scaling.** Trading costs and borrowing fees are assumptions, fixed before the tests and varied in Section 8.2. Equity trades are charged 3 basis points, which reflects commission and half the bid–ask spread for a small trader in large European stocks. A large institution would face market impact closer to the 9 basis points that Frazzini, Israel and Moskowitz (2018) measure for large-capitalisation stocks, which is the tripled-cost case in Table 10. Short positions are charged 0.45% a year to borrow, above the general-collateral rate of about 0.25% at which most stocks could be borrowed in the US data of D'Avolio (2002), and 2% a year for the short-interest signal, whose short side is concentrated in heavily borrowed names, which may be low, since such stocks averaged 4.3% a year in the same data. Futures trades are charged 1 basis point, an assumption based on the narrow spreads and low fees of liquid contracts. Each signal is scaled to 5% annual volatility using its own realised volatility over the previous six months, following Barroso and Santa-Clara (2015), so that all signals are compared on the same footing, and unscaled results are also reported in the repository.

**Risk limit.** A 4% limit on the combined book's drawdown, set in the author's earlier tests, is used here only as a reference point; no test enforces it.

**Inference.** The t-statistics reported are for the mean daily return, and statistics robust to autocorrelation (Newey and West, 1987, with 10 lags) are close to them: 2.58 against 2.53 for trend, 2.41 against 2.32 for low volatility and 0.95 against 0.96 for momentum.

## 6. Results

### 6.1 The development decade

Figure 3 shows each signal's Sharpe ratio over the development decade, after costs and at 5% volatility.

Two signals passed their development test. Trend in futures earned a Sharpe ratio of 0.80 (t = 2.5), with almost the same Sharpe ratio in each half of the decade, and about 19 basis points per trade against a cost of 1. Low volatility in equities earned 0.72 (t = 2.3) and made money in nine of the ten years, and its beta to the

![Figure 3. Annualised Sharpe ratio of each signal over the development decade, after costs and scaled to 5% volatility. *Carry excludes the credit component, which could not be tested (Section 6.5). **The equity value proxy covers 2015– 2022, since its five-year lookback requires earlier data. Source: author's calculations.](fig3.png){width=78%}

![Figure 4. Cumulative return of the three signals that qualified for the combined book, 2008–2022, at 5% volatility after costs. The 2008–2012 check was run after the development tests, with every rule unchanged. Source: author's calculations.](fig4.png){width=78%}

equity universe was 0.02, so the result does not reflect hidden market exposure. Industry-neutral momentum earned 0.30 and was positive in both halves, so it qualified for the combined book as a weak signal without passing its own test.

Among the remaining signals, all of which failed, short-term reversal earned a Sharpe ratio of 0.70 over 2013–2017 and lost money over 2018–2022, the same decay Avellaneda and Lee (2010) report in the US. With turnover of about 94 times capital a year, it also had almost no margin over its costs. The pairs signal earned a Sharpe ratio of 0.02 over the decade, well below the results it showed over 2023–2026 in the author's earlier tests, which suggests those later results may have owed much to the period. Disclosed short interest broke even before costs, industry momentum lost money in the first half, and carry in currencies and bonds made money until 2017 and lost it afterwards. The value proxy, the return from five years to one year ago, lost money in both universes, and in equities with a t-statistic of −1.9: European stocks that had fallen furthest kept underperforming.

### 6.2 The crisis years

The three signals that qualified for the combined book were then run, unchanged, on 2008–2012. Figure 4 shows their cumulative returns over both periods.

Two of the three lost money, as momentum fell about 12% over the five years, mostly in 2008–2009, consistent with the momentum crashes documented by Daniel and Moskowitz (2016). Low volatility also fell about 12%, an unexpected result for a signal that had passed its development test with a t-statistic of 2.3, and trend gained about 4%. Neither loss is statistically significant on its own (t-statistics of −1.0 for momentum and −1.2 for low volatility). For low volatility, however, the difference between its development and crisis-year returns is significant (t = 2.5), and for momentum (t = 1.4) and trend (t = 1.2) it is not. Under the rule set in advance, low volatility and momentum are removed from the combined book, leaving trend as the only signal to survive both periods.

### 6.3 Does volatility management help?

Each signal was run twice (Table 5): as traded, and scaled to 5% volatility using its own recent volatility. The comparison is a test of volatility management in its own right, the idea that exposure should be cut when risk rises (Barroso and Santa-Clara, 2015; Moreira and Muir, 2017).

| Signal | Sharpe ratio, as traded | Sharpe ratio, volatility-managed |
|:--|--:|--:|
| Trend | 0.70 | 0.80 |
| Low volatility | 0.59 | 0.72 |
| Momentum | 0.15 | 0.30 |
| Pairs | 0.15 | 0.02 |

Table: Table 5. Development-decade Sharpe ratios with and without volatility scaling.


Volatility management raised the Sharpe ratio of three of the four signals, as the literature would predict, and lowered that of the pairs. None of the changes is statistically significant: block-bootstrap 95% intervals for the change in Sharpe ratio are [0.00, 0.21] for trend, [−0.03, 0.27] for low volatility, [−0.03, 0.32] for momentum and [−0.26, 0.01] for the pairs. The pairs book's own volatility was low, so scaling it up to 5% enlarged positions through weak stretches. The technique helps only where high volatility precedes poor returns, which is the conclusion Cederburg, O'Doherty, Wang and Yan (2020) reach across 103 equity strategies.

A separate pre-registered test of Moreira and Muir's (2017) strategy on the EURO STOXX 50 itself failed, with an alpha of 0.3% a year over 2013–2022 (Newey–West t-statistic of 0.1). Appendix B gives the details.

### 6.4 Known factors

An equity signal may earn its return by loading on factors that are already well documented. Each equity signal's daily return over its development period was regressed on the six European factors of Fama and French (2015) and Carhart (1997) (market, size, value, profitability, investment and momentum), from Kenneth French's data library, with Newey–West standard errors (Table 6).

| Signal | Return, % a year | Alpha, % a year | t-statistic of alpha | Main factor exposures |
|:-----------------|---------:|---------:|----------:|:------------------------------------|
| Low volatility | 3.8 | 2.5 | 1.7 | Profitability (t = 4.3), large firms (t = −7.0), momentum (t = 7.5) |
| Momentum | 1.6 | −0.6 | −0.5 | Momentum (t = 17.7) |
| Industry momentum | 0.9 | −1.5 | −1.1 | Momentum (t = 19.6) |
| Short interest | −1.3 | −1.6 | −0.9 | Small firms, value, momentum |
| Value proxy (equities) | −3.5 | −2.4 | −1.5 | Value (t = 2.8) |
| Reversal | 0.4 | 0.5 | 0.3 | None material |
| Pairs | 0.1 | 0.5 | 0.3 | None material |

Table: Table 6. Development-period returns and alphas against six European factors, with Newey–West t-statistics.


Known factors explain about a third of low volatility's return. The signal tilts towards larger and more profitable companies, and what remains, 2.5% a year, is not statistically significant. Momentum's return is explained entirely by the published momentum factor, as it should be, since the two are close to the same strategy, and none of the other signals has a significant alpha. The factors, which are measured in US dollars, are close to currency-neutral as long–short returns, and the market factor plays little role because each signal is hedged to zero beta.

### 6.5 The hold-out

Before the hold-out was run, carry's place in the combined book had to be settled. Its credit component could not be tested as specified, because the ICE BofA high-yield spread is available free only for the latest three years, which covers neither the development decade nor the hold-out's lead-in. Its two testable components also lost money over 2018–2022, which fails the combination rule, so carry was excluded and the combined book consisted of trend alone, under exactly its development rules and scaled to 5% volatility. The book was then run once, from 3 January 2023 to 25 September 2026, with a pass criterion, fixed in advance, of a positive return after costs, and Table 7 compares the result with the development decade.

| Futures trend | Development, 2013–2022 | Hold-out, 2023–2026 |
|:--|--:|--:|
| Return, % a year | 4.3 | 3.8 |
| Sharpe ratio | 0.80 | 0.77 |
| t-statistic | 2.5 | 1.5 |
| Worst drawdown | −10.1% | −5.7% |

Table: Table 7. Futures trend in development and on the hold-out, at 5% volatility after costs.


The book passed the criterion, gaining 14.7% over the period, with a loss of 0.2% in 2023 followed by gains in each later year. Its Sharpe ratio of 0.77 is close to the 0.80 of the development decade. Out-of-sample Sharpe ratios usually fall below development results, by a median of 73% among the bank-sponsored strategies studied by Suhonen, Lennkh and Perez (2017). With under four years of data, however, the t-statistic of 1.5 is not significant on its own, as the power analysis in Section 7.2 would predict, and the worst drawdown of 5.7% went beyond the 4% limit, in line with the stress tests in Section 8.

One qualification applies: the hold-out was only partly unseen. Trend's 2023–2026 returns were never examined separately, but they formed part of an aggregate 2010–2026 figure, and the pairs' returns over the same period were examined in the author's earlier tests.

## 7. Multiple testing

A pass mark of t = 2 applied to each signal separately ignores the fact that eleven signals were tried. This section applies three corrections: the deflated Sharpe ratio, bootstrap intervals, and a formal test for data snooping.

**Deflated Sharpe ratio.** Following Bailey and López de Prado (2014), the best Sharpe ratio expected from ten unskilled trials is estimated from the dispersion of the ten signals' daily Sharpe ratios. Annualised, it is 0.68 for the ten long–short signals shown in Figure 5, and counting the volatility-managed index as an eleventh trial raises it to 0.70. The deflated Sharpe ratio (DSR) is then the probability that a signal's true Sharpe ratio exceeds this benchmark, allowing for the length of the sample and the skewness and kurtosis of its returns. A DSR of 0.95 corresponds to the conventional level of significance.

**Bootstrap intervals.** Sharpe ratio confidence intervals are estimated by a block bootstrap with 21-day blocks and 2,000 resamples, which preserves the short-term dependence in daily returns.

Figure 5 shows that the two signals that passed their development tests also lead on this measure, and neither reaches significance once the number of trials is counted. Trend's Sharpe ratio of 0.80 exceeds the benchmark of 0.68 by 0.12, giving a DSR of 0.64 (0.62 with eleven trials), with a 95% interval from 0.21 to 1.41. Low volatility's DSR is 0.55 (0.52 with eleven trials). Every other signal has a DSR of 0.11 or less, and the interval for the equity value proxy lies below zero.

![Figure 5. Development-decade Sharpe ratios with 95% block-bootstrap intervals (21-day blocks, 2,000 resamples) and deflated Sharpe ratios (DSR; Bailey and López de Prado, 2014). The dashed line is the Sharpe ratio expected from the best of ten unskilled trials. A DSR of 0.95 corresponds to conventional significance. Source: author's calculations.](fig5.png){width=78%}

A pass mark of t = 2 on each signal separately is therefore too lenient when several are tried, which is the argument of Harvey, Liu and Zhu (2016), since here it admitted two signals, neither of which reaches significance on the deflated Sharpe ratio. Section 7.3 applies a second correction, which reaches a different answer for trend.

### 7.1 Counting every trial

The correction above counts the ten signals in this paper. The author's earlier tests covered more: variants of the pairs design, small-cap universes, a managed-futures sleeve, two settings of a Kalman filter, positioning signals and an option strategy. Counting every strategy evaluated, about 26 in all, and assuming the same dispersion of results, the best Sharpe ratio expected from luck rises from 0.70 to 0.87. Trend's development Sharpe ratio of 0.80 then falls below the benchmark, and its deflated Sharpe ratio falls from 0.62 to 0.41, and low volatility's falls from 0.52 to 0.31. Many of these trials were variants of one another, however, so the effective number of independent trials is smaller than 26, and the true benchmark lies somewhere between the two figures.

### 7.2 Statistical power

The corrections answer whether any signal is significant. A separate question is whether these tests could have detected a real premium of a realistic size. If a signal's true Sharpe ratio is S, its t-statistic over Y years is roughly S√Y, so the probability of clearing t = 1.96 can be calculated directly, as in Table 8. The calculation assumes independent returns, and the small autocorrelation in these daily series, which moves the t-statistics by less than 0.1, makes little difference.

| Years of data | True Sharpe 0.3 | True Sharpe 0.5 | True Sharpe 0.8 | True Sharpe 1.0 | Sharpe needed for 80% power |
|:--|--:|--:|--:|--:|--:|
| 5 (crisis years) | 10% | 20% | 43% | 61% | 1.25 |
| 8 (equity value proxy) | 13% | 29% | 62% | 81% | 0.99 |
| 10 (development decade) | 16% | 35% | 72% | 89% | 0.89 |

Table: Table 8. Probability of passing a t = 1.96 test, by sample length and true Sharpe ratio.


Over the development decade, a signal with a true Sharpe ratio of 0.5, which would be a good result for a single long–short premium after costs, would pass the t = 2 test only about a third of the time. The crisis-years check is weaker still. Most of the tests in this paper could therefore not have confirmed a premium of the size the literature reports, even had it been present. The failures should be read accordingly: they show only that these signals could not be confirmed with this data. That is consistent with the larger studies discussed in Section 2, where samples long and broad enough to have power reach more positive conclusions.

### 7.3 A formal test for data snooping

The deflated Sharpe ratio infers the benchmark for luck from the dispersion of the signals' results. A more direct approach is to ask, using the signals' actual return series and the correlations between them, whether any of them has a positive expected return once the selection of the best is allowed for. White's (2000) Reality Check and Hansen's (2005) test for superior predictive ability (SPA) do this, by comparing the best signal's studentised mean return with its distribution under the hypothesis that none of the signals has an edge. Both were applied to the nine long–short signals that share the 2013–2022 sample, using a stationary bootstrap with an average block of 21 days, run five times with 10,000 resamples each to check that the result does not depend on the random draw.

The hypothesis that none of the nine has a positive expected return is rejected at the 5% level, with p-values between 0.043 and 0.049 across the five runs for both the Reality Check and Hansen's consistent SPA test, and trend is the best signal (t = 2.6). The two corrections therefore disagree: the SPA test finds trend's edge significant, if narrowly, while the deflated Sharpe ratio does not. The difference lies in what each counts. The SPA test uses only the signals tested in this paper and the correlations between them, while the deflated Sharpe ratio infers a benchmark from the spread of results and, in Section 7.1, also counts trials from the wider project. The evidence for trend is borderline: significant under one standard correction by a narrow margin, and insignificant under the stricter one.

## 8. Stress tests

A Sharpe ratio summarises average performance and says little about how bad a strategy's worst periods can be. This section applies three kinds of stress test to the three signals that qualified for the combined book. The tests are descriptive and were not used to select signals. No rule was changed and no signal added or removed because of them, and the 2023–2026 hold-out, which contains the April 2025 tariff shock, is not used.

### 8.1 Historical episodes

Table 9 shows each signal's return, and its worst week, in six episodes of market stress, alongside the equal-weighted return of the European equity universe.

| Episode | European equities | Trend | Low volatility | Momentum |
|:--|--:|--:|--:|--:|
| Lehman, Sep–Nov 2008 | −30.6% | +3.6% (−1.0%) | +1.9% (−1.8%) | −0.9% (−1.8%) |
| Momentum crash, Mar–May 2009 | +34.1% | −3.7% (−1.0%) | −2.4% (−1.4%) | −2.8% (−1.4%) |
| Euro crisis, Jul–Sep 2011 | −19.0% | −2.3% (−2.4%) | −4.2% (−2.6%) | −3.0% (−2.0%) |
| Swiss franc unpeg, Jan 2015 | +5.1% | +1.4% (−0.1%) | +2.8% (+0.3%) | +1.5% (+0.6%) |
| Covid crash, Feb–Mar 2020 | −34.9% | +3.0% (−1.2%) | −0.7% (−2.0%) | +1.9% (−1.3%) |
| Rate shock, Jan–Oct 2022 | −16.8% | +12.0% (−1.2%) | +4.8% (−1.2%) | −8.6% (−2.4%) |

Table: Table 9. Return in six episodes of market stress, with the worst week in brackets.


Trend made money in three of the four sell-offs, Lehman, Covid and the 2022 rate shock, and lost money in the euro crisis and the 2009 rebound, when markets reversed or changed direction repeatedly. That is the pattern the literature describes: trend gains from sustained moves and loses when markets reverse (Hurst, Ooi and Pedersen, 2017). Momentum's worst episode was 2022, when it lost 8.6%, and low volatility's worst was the euro crisis. During the episodes the two equity signals diversified each other less (a correlation of 0.41, against 0.29 on other days), although correlations measured in volatile periods are biased upwards (Forbes and Rigobon, 2002). Trend's correlation with both stayed close to zero.

### 8.2 Sensitivity to assumptions

Table 10 shows how each signal's development Sharpe ratio changes when one assumption is made less favourable.

| Signal | Base | Costs ×2 | Costs ×3 | One more day before trading | Borrow at 3% | No volatility scaling |
|:--|--:|--:|--:|--:|--:|--:|
| Trend | 0.80 | 0.76 | 0.72 | 0.84 | – | 0.70 |
| Low volatility | 0.72 | 0.68 | 0.65 | 0.68 | 0.45 | 0.59 |
| Momentum | 0.30 | 0.22 | 0.14 | 0.34 | 0.05 | 0.15 |

Table: Table 10. Development-decade Sharpe ratio when one assumption is made less favourable.


Trend is robust to every change tested. Low volatility withstands higher costs and a delay in trading. If borrowing costs rise to 3% a year, however, it loses more than a third of its Sharpe ratio, which matters because the names it shorts, the most volatile stocks, are the kind most likely to become expensive to borrow. For momentum, tripling costs or raising borrow to 3% removes most of the return.

### 8.3 Hypothetical scenarios

Table 11 sets out losses under scenarios beyond the historical record, each built from a stated assumption applied to the signal's measured behaviour, at its 5% volatility target.

| Scenario | Trend | Low volatility | Momentum |
|:--|--:|--:|--:|
| Normal: 1-in-100 weekly loss | 1.9% | 1.8% | 2.0% |
| All futures markets move together | 5.1% | – | – |
| Crowded unwind: worst five days in the sample, ×2 | – | 5.9% | 6.7% |

Table: Table 11. Losses under hypothetical scenarios, at 5% volatility.


The scenario for trend assumes that its markets become perfectly correlated, which raises the book's volatility by a factor of 2.7. The crowded-unwind scenario for the equity signals is modelled on episodes such as August 2007, when many quantitative equity funds holding similar positions sold them at once (Khandani and Lo, 2011).

The main implication concerns risk limits. Under several of these scenarios a single signal could lose more than 4% of capital within a week, faster than a drawdown limit applied to daily closing prices can respond. As earlier tests found when such a limit was first applied, a drawdown limit has to be met mainly through position size, with any stop acting as a last resort.

### 8.4 Robustness to the price data

The futures prices used throughout are continuous front-month series that are not adjusted for contract rolls, which is the main weakness in the data behind the one signal that survived. As a check, the trend rules were rerun without change on exchange-traded funds tracking the same 15 markets, whose prices have no roll jumps and whose commodity funds bear the real cost of rolling. The check was not used to select or change anything, and it is reported in full in Table 12.

| Trend, same rules | Futures | Exchange-traded funds |
|:--|--:|--:|
| Crisis years, 2008–2012 | Sharpe 0.18 | Sharpe 0.58 |
| Development, 2013–2022 | Sharpe 0.80 | Sharpe 0.88 |
| Hold-out, 2023–2026 | Sharpe 0.77 | Sharpe 1.02 |

Table: Table 12. Trend's Sharpe ratio on futures and on exchange-traded funds tracking the same markets.


The two versions have a daily correlation of 0.84, and the fund-based version is stronger in every period, with the largest difference in the crisis years, which indicates that the unadjusted rolls understated trend's results. The comparison is not exact, since some funds start later, charge fees or only approximate the futures contract, so the fund results are best read as a check on the direction of the bias.

![Figure 6. Cumulative return of one positioning signal, following speculators' weekly change in net position across six futures markets, 2019–2026, traded from three dates. The Tuesday series uses information not yet published. Source: CFTC Commitments of Traders; author's calculations.](fig6.png){width=78%}

## 9. Timing and implementation

### 9.1 The hindsight gap in positioning data

The CFTC's Commitments of Traders report describes positions as of Tuesday but is published on Friday afternoon. To measure the cost of ignoring that lag, one simple signal, following speculators' weekly change in net positioning across six futures markets, was traded three times over 2019–2026: from the Tuesday close the report describes, from the Friday close after publication, and from the following Monday's close.

The signal lost money in all three versions. Dated to Tuesday, it lost about 1% a year less than when traded from Friday, because speculators' positions continued to move prices between the two dates (Figure 6), and a backtest that dated the data to Tuesday would count that difference as skill. The difference is not statistically significant (a Newey–West t-statistic of 0.7 on the weekly differences), so it shows the direction and rough size of the bias without measuring it precisely. Because following speculators lost money, the opposite rule looked promising, but when written down in advance and tested on 2010–2018 it failed (Sharpe ratio −0.19, t = −0.6).

### 9.2 Implementation errors

Two errors found during this work would, had they gone unnoticed, have changed one conclusion and invalidated one test. In the short-interest data, the French regulator's file leaves most superseded disclosures without an end date, and treating them as still active produced, on some dates, more than 400% of a company's shares apparently sold short. The faulty run showed the short-interest signal losing 2.3% a year, as if heavily shorted stocks were being squeezed, while the corrected run showed a break-even. In the crisis-years check, a start date carried over from the development tests meant the first run covered only six months of the five-year window. In the author's earlier tests, two further errors were of the same kind: a risk-sizing routine that gave some pairs negative weights, so that they traded in the wrong direction, and a futures sleeve that sat uninvested for its first year.

None of these was found by rereading code. Each was found because a number looked implausible: a short position above 100% of shares, an empty year, a weight below zero, a flat line. Checks on intermediate results are therefore as necessary as checks on the final ones, which is why they form step 12 of the framework.

## 10. Limitations

**Survivorship bias.** The equity universe uses today's constituents throughout, so companies that left the index, often after poor performance, are missing, and the bias grows the further back the tests go. Its direction for long–short signals is not certain, and its size has not been measured.

**Unadjusted futures prices.** The continuous futures series are not adjusted for contract rolls, which adds noise, particularly in energy markets where the gap between contracts can be large. The check in Section 8.4 indicates that this understated trend's results, and a test on properly roll-adjusted contract data would settle the size of the effect.

**Price-based proxies.** The value signal uses past returns in place of accounting data, since point-in-time fundamentals were not available. Its failure is therefore evidence against the proxy, and says little about value measured from company accounts.

**Classification and coverage.** Yahoo Finance's industry labels are narrow, so only 10 to 15 industries had enough eligible stocks, which limits the breadth of the industry-neutral signals. Before October 2008 Swedish and Danish stocks are measured in local currency, and the short-interest test covers only French and UK names.

**Costs.** Costs are fixed assumptions, drawn in part from US evidence, and the equity charge is below the market impact a large institution would face, a case covered only by the tripled-cost test in Table 10. Borrowing fees on specific names also vary in ways a fixed charge cannot capture.

**Design choices.** Several choices, each fixed in advance, could reasonably have been made differently: the scaling of every signal to 5% volatility, a combination rule that admitted momentum despite its failing its own test, fixed trading costs, factors measured in US dollars, and the assumption in Section 7.1 that the wider project's trials share the dispersion of those tested here. Section 8.2 tests only some of them.

**Verification of the protocol.** The dated specifications were recorded in working notes, and the log published with the code was committed after the tests were run, so the order of specification and testing rests on those notes and cannot be verified independently. Tests added from here on are committed to the repository before they are run.

**Independence of the periods.** The development decade and the crisis years were chosen before the tests. The signals themselves, however, were chosen from a literature that had already seen much of this history. Pre-registration limits overfitting within this study, and it cannot remove the selection already present in the published record.

### 10.1 Planned extensions

Six further steps would close the main gaps above. They are being added for the next version of this paper:

1. Bounds on the size of survivorship bias, from tests on later sub-periods and on a universe with stocks removed.
2. Borrowing costs linked to each stock's short interest, in place of a fixed charge.
3. An estimate of the effective number of independent trials, found by grouping correlated strategies.
4. A false-discovery-rate correction, alongside the two corrections used here.
5. A comparison of the trend signal with a public trend-following benchmark.
6. Pre-registration committed to the public repository, with a timestamp, before each test is run.

## 11. Conclusion

Eleven well-documented signals were tested under rules fixed before each test was run. Only trend across 15 futures markets made money in the development decade, the crisis years and the hold-out, with a Sharpe ratio of 0.77 against 0.80 in development, a result that held on exchange-traded funds tracking the same markets. Once every signal tried is counted, however, even trend falls short of a clear verdict (Section 7.3). The failures of the other signals indicate only what could not be confirmed with this data. Over ten years, a signal with a true Sharpe ratio of 0.5 would pass a t = 2 test only about a third of the time, which is consistent with larger studies that reach more positive conclusions (Jensen, Kelly and Pedersen, 2023).

The pattern of results across periods is also informative. Low volatility and momentum, the equity signals that did best over 2013–2022, both lost money over 2008–2012, and for low volatility the difference between the two periods is statistically significant (t = 2.5), which indicates that its performance depended on the market regime. The one signal that held up spreads its positions across equity indices, bonds, commodities and currencies, consistent with the view that premia found across many unrelated markets are more robust than those confined to one (Asness, Moskowitz and Pedersen, 2013; Hurst, Ooi and Pedersen, 2017). The work also shows how much a backtest's conclusions depend on details of data handling, such as whether data is dated to its publication or whether a data file's records end when they appear to. The errors found here did not all push in the same direction, so checks are needed on favourable and unfavourable results alike. Established tools, combined into one framework and applied in full, show how far the verdict on a well-known signal depends on each step of the testing.

Table 3 sets out, step by step, what each part of the framework showed in this study.

## Data and code availability

All data are public, with sources given in Section 4. The code, the dated specifications and the log of every test are at github.com/Yasanji/SystematicTradingResearch.

## References

Arnott, R., Harvey, C. R., and Markowitz, H. (2019). A backtesting protocol in the era of machine learning. Journal of Financial Data Science 1(1), 64–74.

Asness, C. S., Moskowitz, T. J., and Pedersen, L. H. (2013). Value and momentum everywhere. Journal of Finance 68(3), 929–985.

Avellaneda, M., and Lee, J.-H. (2010). Statistical arbitrage in the US equities market. Quantitative Finance 10(7), 761–782.

Bailey, D. H., and López de Prado, M. (2014). The deflated Sharpe ratio: correcting for selection bias, backtest overfitting and non-normality. Journal of Portfolio Management 40(5), 94–107.

Baker, M., Bradley, B., and Wurgler, J. (2011). Benchmarks as limits to arbitrage: understanding the low-volatility anomaly. Financial Analysts Journal 67(1), 40–54.

Barroso, P., and Santa-Clara, P. (2015). Momentum has its moments. Journal of Financial Economics 116(1), 111–120.

Carhart, M. M. (1997). On persistence in mutual fund performance. Journal of Finance 52(1), 57–82.

Cederburg, S., O'Doherty, M. S., Wang, F., and Yan, X. (2020). On the performance of volatility-managed portfolios. Journal of Financial Economics 138(1), 95–117.

Daniel, K., and Moskowitz, T. J. (2016). Momentum crashes. Journal of Financial Economics 122(2), 221–247.

D'Avolio, G. (2002). The market for borrowing stock. Journal of Financial Economics 66(2–3), 271–306.

Do, B., and Faff, R. (2010). Does simple pairs trading still work? Financial Analysts Journal 66(4), 83–95.

Engle, R. F., and Granger, C. W. J. (1987). Co-integration and error correction: representation, estimation, and testing. Econometrica 55(2), 251–276.

Fama, E. F., and French, K. R. (2015). A five-factor asset pricing model. Journal of Financial Economics 116(1), 1–22.

Forbes, K. J., and Rigobon, R. (2002). No contagion, only interdependence: measuring stock market co-movements. Journal of Finance 57(5), 2223–2261.

Frazzini, A., Israel, R., and Moskowitz, T. J. (2018). Trading costs. Working paper, available at SSRN 3229719.

Frazzini, A., and Pedersen, L. H. (2014). Betting against beta. Journal of Financial Economics 111(1), 1–25.

Gatev, E., Goetzmann, W. N., and Rouwenhorst, K. G. (2006). Pairs trading: performance of a relative-value arbitrage rule. Review of Financial Studies 19(3), 797–827.

Hansen, P. R. (2005). A test for superior predictive ability. Journal of Business and Economic Statistics 23(4), 365–380.

Harvey, C. R., Liu, Y., and Zhu, H. (2016). …and the cross-section of expected returns. Review of Financial Studies 29(1), 5–68.

Hurst, B., Ooi, Y. H., and Pedersen, L. H. (2017). A century of evidence on trend-following investing. Journal of Portfolio Management 44(1), 15–29.

Jensen, T. I., Kelly, B., and Pedersen, L. H. (2023). Is there a replication crisis in finance? Journal of Finance 78(5), 2465–2518.

Khandani, A. E., and Lo, A. W. (2011). What happened to the quants in August 2007? Evidence from factors and transactions data. Journal of Financial Markets 14(1), 1–46.

Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H., and Vrugt, E. B. (2018). Carry. Journal of Financial Economics 127(2), 197–225.

Maillard, S., Roncalli, T., and Teïletche, J. (2010). The properties of equally weighted risk contribution portfolios. Journal of Portfolio Management 36(4), 60–70.

McLean, R. D., and Pontiff, J. (2016). Does academic research destroy stock return predictability? Journal of Finance 71(1), 5–32.

Moreira, A., and Muir, T. (2017). Volatility-managed portfolios. Journal of Finance 72(4), 1611–1644.

Moskowitz, T. J., and Grinblatt, M. (1999). Do industries explain momentum? Journal of Finance 54(4), 1249–1290.

Moskowitz, T. J., Ooi, Y. H., and Pedersen, L. H. (2012). Time series momentum. Journal of Financial Economics 104(2), 228–250.

Newey, W. K., and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica 55(3), 703–708.

Suhonen, A., Lennkh, M., and Perez, F. (2017). Quantifying backtest overfitting in alternative beta strategies. Journal of Portfolio Management 43(2), 90–104.

White, H. (2000). A reality check for data snooping. Econometrica 68(5), 1097–1126.

## Appendix A: signal specifications

All signals except the volatility-managed index are rebalanced weekly, traded at the next trading day's close, and scaled to 5% annual volatility using their own realised volatility over the previous six months. Equity signals other than pairs, which are hedged pair by pair, are hedged to zero market beta. Full code and dated specifications are in the repository.

| Signal | Universe | Measure | Position |
|:--------------|:--------------|:----------------------------|:----------------------------------|
| Pairs | STOXX 600, same industry and currency | Spread of cointegrated pairs against a 90-day rolling mean | Enter at ±2, exit at 0.4, stop at 4 (latched); ten slots, equal risk |
| Short-term reversal | STOXX 600 | Past week's return, within industry | Buy the bottom fifth, short the top fifth |
| Momentum | STOXX 600 | Return from 12 months to 1 month ago, within industry | Buy the top fifth, short the bottom fifth |
| Industry momentum | STOXX 600 | Industry average of the same measure | Buy the top fifth of industries, short the bottom fifth |
| Low volatility | STOXX 600 | Past year's daily volatility, within industry | Buy the steadiest fifth, short the most volatile fifth |
| Short interest | French and UK names | Disclosed net short positions as a share of issued shares, from publication | Short the most-shorted fifth, buy unshorted names, by country |
| Value proxy (equities) | STOXX 600 | Return from five years to one year ago, within industry | Buy the bottom fifth, short the top fifth |
| Trend | 15 futures | Sign of the past 12 months' return | Long or short each market at 10% volatility |
| Carry | Currencies and Treasury futures | Interest-rate differential to the US; yield over three-month bills | Long the two highest and short the two lowest currencies; long the highest and short the lowest bond |
| Value proxy (futures) | 15 futures | Return from five years to one year ago | Buy the cheapest third, short the dearest third |
| Volatility-managed index | EURO STOXX 50 (S&P 500 for comparison) | Realised variance over the previous month, against the previous three years | Hold the index at a weight inversely proportional to recent variance, capped at 2, rebalanced monthly; tested on alpha over the index |

Table: Table A1. Signal specifications.


## Appendix B: the volatility-managed index

Moreira and Muir (2017) find that scaling market exposure by the inverse of recent variance raises Sharpe ratios, while Cederburg, O'Doherty, Wang and Yan (2020), examining 103 equity strategies, find that volatility-managed versions do not systematically beat unmanaged ones in real time. A separate pre-registered test applied Moreira and Muir's original strategy to the equity market itself: holding the EURO STOXX 50 with a weight inversely proportional to its realised variance over the previous month, scaled to its own variance over the previous three years and capped at twice capital. Measured in excess of the cash rate, so that unused capital earns interest and any leverage pays for it, its alpha over the index was 0.3% a year over 2013–2022, with a Newey–West t-statistic of 0.1, negative over 2018–2022 and negative over 2008–2012, so it fails the test. The same strategy on the S&P 500, run for comparison with the original study, pointed the way Moreira and Muir found, with an alpha of 4.4% a year over 2013–2022 and 13.6% over 2008–2012 (Newey–West t-statistics of 1.1 and 1.8), and neither is statistically significant at conventional levels. The strategy's leverage, which averaged about 1.4 times capital, is financed at the three-month rate in both cases.

## Appendix C: formulas

All statistics use daily returns $r_t$ over $T$ days, in excess of cash. The class or function that implements each formula in the accompanying code is given in brackets.

**Sharpe ratio and t-statistic** (`stats.sharpe_ratio`, `stats.t_statistic`). With mean $\bar r$ and standard deviation $s$,
$$\text{SR} = \sqrt{252}\,\frac{\bar r}{s}, \qquad t = \sqrt{T}\,\frac{\bar r}{s}.$$

**Newey–West t-statistic** (`stats.newey_west_t`). With autocovariances $\hat\gamma_\ell$ of the demeaned returns and $L = 10$ lags,
$$\hat\sigma^2_{NW} = \hat\gamma_0 + 2\sum_{\ell=1}^{L}\Big(1-\frac{\ell}{L+1}\Big)\hat\gamma_\ell, \qquad t_{NW} = \frac{\bar r}{\sqrt{\hat\sigma^2_{NW}/T}}.$$

**Volatility scaling** (`Backtest.run`). Each day's unscaled return is multiplied by $0.05/\hat\sigma_{t-1}$, where $\hat\sigma_{t-1}$ is the annualised volatility of the unscaled returns over the previous 126 days.

**Deflated Sharpe ratio** (`DeflatedSharpe`). With $N$ trials whose daily Sharpe ratios have standard deviation $\sigma_{SR}$, the Sharpe ratio expected from the best of $N$ unskilled trials is
$$\text{SR}_0 = \sigma_{SR}\Big[(1-\gamma)\,\Phi^{-1}\Big(1-\frac{1}{N}\Big) + \gamma\,\Phi^{-1}\Big(1-\frac{1}{Ne}\Big)\Big],$$
where $\gamma \approx 0.5772$ is the Euler–Mascheroni constant and $\Phi$ the standard normal distribution function. With a signal's daily Sharpe ratio $\widehat{\text{SR}}$, skewness $\hat\gamma_3$ and kurtosis $\hat\gamma_4$,
$$\text{DSR} = \Phi\!\left(\frac{(\widehat{\text{SR}}-\text{SR}_0)\sqrt{T-1}}{\sqrt{1-\hat\gamma_3\,\widehat{\text{SR}}+\frac{\hat\gamma_4-1}{4}\,\widehat{\text{SR}}^2}}\right).$$

**Power** (`PowerAnalysis`). A signal with true annual Sharpe ratio $S$ tested over $Y$ years passes a test at $t = 1.96$ with probability approximately $\Phi(S\sqrt{Y} - 1.96)$.

**Reality Check and SPA test** (`RealityCheckSPA`). For each of $m$ signals, let $z_k = \sqrt{T}\,\bar r_k/\hat\omega_k$, where $\hat\omega_k$ is the bootstrap standard deviation of $\sqrt{T}\,\bar r_k$. The test statistic is $\max(\max_k z_k, 0)$. Its distribution under the hypothesis that no signal has a positive expected return is estimated by a stationary bootstrap with an average block of 21 days. The Reality Check recentres every signal's bootstrap mean on its sample mean; the SPA test recentres only signals with $z_k \ge -\sqrt{2\log\log T}$, which makes it less sensitive to poor signals.
