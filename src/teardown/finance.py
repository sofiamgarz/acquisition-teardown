"""Time value of money: NPV, IRR (root finding), MOIC and a deal cash-flow schedule."""

from __future__ import annotations

from collections.abc import Sequence


def npv(rate: float, cash_flows: Sequence[float]) -> float:
    """Net present value; cash_flows[t] arrives at the end of year t (t = 0 is today)."""
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cash_flows))


def npv_derivative(rate: float, cash_flows: Sequence[float]) -> float:
    return sum(-t * cf / (1 + rate) ** (t + 1) for t, cf in enumerate(cash_flows))


def sign_changes(cash_flows: Sequence[float]) -> int:
    signs = [cf > 0 for cf in cash_flows if cf != 0]
    return sum(a != b for a, b in zip(signs, signs[1:], strict=False))


def irr(
    cash_flows: Sequence[float], *, low: float = -0.99, high: float = 10.0, tol: float = 1e-10
) -> float | None:
    """Internal rate of return: the rate r with NPV(r) = 0.

    Safeguarded Newton: each Newton step is kept only if it stays inside the current
    bracket [low, high]; otherwise the method falls back to bisection. Bisection alone
    converges linearly (one bit per step); Newton converges quadratically near the root.
    Returns None when NPV does not change sign on the bracket (no IRR there).
    With one sign change in the cash flows (pay first, receive later) Descartes' rule of
    signs guarantees at most one positive root of the NPV polynomial in 1/(1+r),
    so the IRR found is the only one.
    """
    f_low, f_high = npv(low, cash_flows), npv(high, cash_flows)
    if f_low == 0:
        return low
    if f_high == 0:
        return high
    if (f_low > 0) == (f_high > 0):
        return None
    x = (low + high) / 2
    for _ in range(200):
        fx = npv(x, cash_flows)
        if abs(fx) < tol:
            return x
        if (fx > 0) == (f_low > 0):
            low, f_low = x, fx
        else:
            high = x
        d = npv_derivative(x, cash_flows)
        newton = x - fx / d if d else None
        x = newton if newton is not None and low < newton < high else (low + high) / 2
        if high - low < tol:
            return x
    return x


def moic(cash_flows: Sequence[float]) -> float | None:
    """Multiple on invested capital: money returned / money put in."""
    invested = -sum(cf for cf in cash_flows if cf < 0)
    returned = sum(cf for cf in cash_flows if cf > 0)
    return returned / invested if invested else None


def deal_cash_flows(
    price: float,
    start_fcf: float,
    target_fcf: float,
    *,
    years: int = 7,
    ramp_years: int = 2,
    exit_multiple: float = 12.0,
) -> list[float]:
    """Pay `price` today; free cash flow moves linearly from `start_fcf` to `target_fcf`
    over `ramp_years`, then holds; at the end the business is sold for
    `exit_multiple` x the final year's free cash flow (zero if that is negative)."""
    flows = [-price]
    for t in range(1, years + 1):
        share = min(t / ramp_years, 1.0) if ramp_years > 0 else 1.0
        flows.append(start_fcf + (target_fcf - start_fcf) * share)
    flows[-1] += max(flows[-1], 0.0) * exit_multiple
    return flows
