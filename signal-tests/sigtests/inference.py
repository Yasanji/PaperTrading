"""Statistics for judging whether a backtest result is real or luck.

All functions take daily returns. The tests and their sources:
- Newey-West t-statistic: a t-statistic that allows for autocorrelation
- Deflated Sharpe ratio (Bailey and Lopez de Prado, 2014): adjusts for
  the number of strategies tried and for fat tails
- Block bootstrap: confidence intervals for the Sharpe ratio
- White's Reality Check and Hansen's SPA test: is the best of several
  strategies better than zero, given that we picked the best?
- Power: how likely a test of this length was to detect a real premium
"""

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew

from .transforms import TRADING_DAYS

EULER_GAMMA = 0.5772156649


def newey_west_t(returns, lags=10):
    """t-statistic of the mean, with Newey-West standard errors (Bartlett weights)."""
    x = np.asarray(returns)
    n = len(x)
    d = x - x.mean()
    variance = d @ d / n
    for lag in range(1, lags + 1):
        weight = 1 - lag / (lags + 1)
        variance += 2 * weight * (d[lag:] @ d[:-lag]) / n
    return x.mean() / np.sqrt(variance / n)


def power(annual_sharpe, years, critical=1.96):
    """Chance that a strategy with this true Sharpe ratio passes t > 1.96."""
    return norm.cdf(annual_sharpe * np.sqrt(years) - critical)


class DeflatedSharpe:
    """Deflated Sharpe ratio.

    With N strategies tried, the best one will show a positive Sharpe ratio
    even if none has any skill. `benchmark(N)` is the Sharpe ratio expected
    from the best of N unskilled strategies; the DSR is the probability that
    a strategy's true Sharpe ratio beats that benchmark.
    Sharpe ratios here are daily (not annualised).
    """

    def __init__(self, trial_returns):
        daily_sharpes = [r.mean() / r.std() for r in trial_returns]
        self.sharpe_spread = np.std(daily_sharpes, ddof=1)

    def benchmark(self, n_trials):
        g = EULER_GAMMA
        return self.sharpe_spread * (
            (1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * np.e))
        )

    def dsr(self, returns, n_trials):
        x = np.asarray(returns)
        sr = x.mean() / x.std()
        # skewness and kurtosis widen the error on a Sharpe ratio
        noise = 1 - skew(x) * sr + (kurtosis(x, fisher=False) - 1) / 4 * sr**2
        return norm.cdf((sr - self.benchmark(n_trials)) * np.sqrt(len(x) - 1) / np.sqrt(noise))


class BlockBootstrap:
    """Confidence interval for an annualised Sharpe ratio.

    Resamples the returns in blocks of 21 days, so that a month's
    autocorrelation is kept inside each block. The random generator is
    passed in so results can be repeated exactly.
    """

    def __init__(self, rng, block=21, resamples=2000):
        self.rng = rng
        self.block = block
        self.resamples = resamples

    def sharpe_interval(self, returns, level=0.95):
        x = np.asarray(returns)
        n = len(x)
        sharpes = []
        for _ in range(self.resamples):
            starts = self.rng.integers(0, n - self.block, n // self.block)
            idx = np.concatenate([np.arange(a, a + self.block) for a in starts])
            y = x[idx]
            sharpes.append(y.mean() / y.std() * np.sqrt(TRADING_DAYS))
        tail = (1 - level) / 2 * 100
        return np.percentile(sharpes, tail), np.percentile(sharpes, 100 - tail)


class RealityCheckSPA:
    """White's Reality Check and Hansen's SPA test, with a stationary bootstrap.

    Question: given that we looked at m strategies and picked the best,
    is the best one's mean return still significantly above zero?
    The stationary bootstrap draws blocks of random length (average
    `mean_block` days). Returns the two p-values.
    """

    def __init__(self, resamples=10000, mean_block=21):
        self.resamples = resamples
        self.p_new_block = 1 / mean_block

    def bootstrap_means(self, X, seed):
        rng = np.random.default_rng(seed)
        n, m = X.shape
        means = np.empty((self.resamples, m))
        for b in range(self.resamples):
            # a new block starts on each day with probability 1/mean_block
            new_block = rng.random(n) < self.p_new_block
            new_block[0] = True
            starts = np.flatnonzero(new_block)
            block_id = np.cumsum(new_block) - 1
            random_starts = rng.integers(0, n, n)[starts]
            idx = (random_starts[block_id] + np.arange(n) - starts[block_id]) % n
            means[b] = X[idx].mean(0)
        return means

    def p_values(self, X, seed):
        n = X.shape[0]
        mu = X.mean(0)
        boot = self.bootstrap_means(X, seed)
        omega = np.sqrt(n) * boot.std(0)
        z = np.sqrt(n) * mu / omega
        observed = max(z.max(), 0)

        # Reality Check: centre every strategy on its own mean
        rc_stats = np.maximum((np.sqrt(n) * (boot - mu) / omega).max(1), 0)
        # SPA: only recentre strategies that are not clearly bad
        threshold = np.sqrt(2 * np.log(np.log(n)))
        recentre = mu * (z >= -threshold)
        spa_stats = np.maximum((np.sqrt(n) * (boot - recentre) / omega).max(1), 0)
        return (rc_stats >= observed).mean(), (spa_stats >= observed).mean()


def factor_alpha(returns, factors, lags=10):
    """Annual alpha in % and its Newey-West t-statistic after regressing on factors."""
    d = pd.concat([returns.rename("y"), factors], axis=1, join="inner").dropna()
    X = np.column_stack([np.ones(len(d)), d[factors.columns].values])
    y = d.y.values
    n = len(y)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b

    # Newey-West covariance of the coefficients
    Xe = X * e[:, None]
    S = Xe.T @ Xe / n
    for lag in range(1, lags + 1):
        G = Xe[lag:].T @ Xe[:-lag] / n
        S += (1 - lag / (lags + 1)) * (G + G.T)
    Q = np.linalg.inv(X.T @ X / n)
    se = np.sqrt(np.diag(Q @ S @ Q / n))
    return b[0] * TRADING_DAYS * 100, b[0] / se[0]


def episode_returns(returns, episodes):
    """Total return in % over each (name, start, end) window."""
    return {name: ((1 + returns[a:b]).prod() - 1) * 100 for name, a, b in episodes}
