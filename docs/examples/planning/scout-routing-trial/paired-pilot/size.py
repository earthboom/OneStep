"""Exact conditional McNemar test, power averaged over the discordance count."""
import argparse
from math import comb


def binomial_cdf(k, n, p):
    return sum(comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k + 1))


def upper_bound(k, n, alpha):
    if k == n:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(60):
        mid = (low + high) / 2
        if binomial_cdf(k, n, mid) > alpha:
            low = mid
        else:
            high = mid
    return high


def add_trial(probs, p):
    return [a * (1 - p) + b * p for a, b in zip(probs + [0.0], [0.0] + probs)]


def plan(q, difference=.10, target=.80):
    if not 0 < difference <= q <= 1:
        raise ValueError("Require 0 < improvement <= discordance <= 1.")
    discord = null = win = [1.0]
    reject = [0.0]
    for n in range(1, 1501):
        discord = add_trial(discord, q)
        null = add_trial(null, .5)
        win = add_trial(win, (.5 + difference / (2 * q)))
        null_tail = power_given_d = 0.0
        for k in range(n, n // 2, -1):
            null_tail += null[k]
            if null_tail > .025:
                break
            power_given_d += win[k]
        reject.append(power_given_d)
        power = sum(prob * cond for prob, cond in zip(discord, reject))
        if n >= 177 and n % 3 == 0 and power >= target:
            return n, power
    raise ValueError("Increase search range.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("discordant", type=int)
    parser.add_argument("total", type=int)
    args = parser.parse_args()
    if not 0 <= args.discordant <= args.total or args.total < 1:
        parser.error("Require 0 <= discordant <= total and total >= 1.")
    upper = upper_bound(args.discordant, args.total, .10)
    print(f"90% upper discordance bound: {upper:.6f}")
    for q in sorted(set([.10, .20, .40, .60, max(.10, upper)])):
        n, power = plan(q)
        print(f"q={q:.6f}   {n} pairs   {n//3}/type   power={power:.5f}")
