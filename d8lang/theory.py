"""Closed forms of the token-cost model (docs/THEORY.md) and a brute-force simulator used to test them."""
from __future__ import annotations


def total_full(N, R, P, m, sequential=False):
    """Theorem 1: total tokens with full history (parallel rounds; sequential adds same-round reads)."""
    t = N * R * P + N * N * m * R * (R - 1) / 2 + N * R * m
    return t + (R * m * N * (N - 1) / 2 if sequential else 0)


def simulate(N, R, P, m, sequential=False, rho=1.0, C=0, ledger=None):
    """Brute force: walk every call of every round and add what it reads and writes.
    ledger(r) -> tokens of the ledger read in round r (replaces the history) when given."""
    total, written = 0.0, 0
    for r in range(1, R + 1):
        for i in range(N):
            hist = ledger(r) if ledger else rho * m * (written + (i if sequential else 0))
            total += P + C + hist + rho * m
        written += N
    return total


def d8_saves(N, R, m, rho, C):
    """Theorem 2: True iff the codebook language reduces total tokens."""
    return (1 - rho) * m * (N * (R - 1) / 2 + 1) > C


def rho_floor(alpha, beta):
    """Theorem 3: lowest reachable per-message ratio."""
    return alpha + (1 - alpha) * beta


def ledger_history_bound(N, R, k, l):
    """Theorem 4: upper bound of ledger history reads when each round adds <= k claims of l tokens."""
    return N * k * l * R * (R - 1) / 2


def alias_saves(u, q, t, a, c, e):
    """Theorem 5: True iff an alias reduces total tokens."""
    return u * (q + 1) * (t - a) > c * e
