#!/usr/bin/env python3
"""Arithmetic checks on numbers read off a submission's tables.

Every check here is a constraint that real computed results satisfy by
construction and that invented numbers often break. A pass is not proof the
numbers are genuine (they could come from real code run on the wrong data);
a failure is a question for the authors, never a verdict. Runs locally on
numbers you type in: nothing leaves the machine.

Subcommands (values are space-separated; a FAIL line is printed per violation):

  grain   --n N [--scale 100] [--step 1] VALUES
          Each value must be (k*step/N)*scale for an integer k, at the
          reported decimals. Percent over N items: --n 300. Mean rank over
          N judgments with half-rank ties: --step 0.5 --scale 1.
  ranksum --k K VALUES
          Mean ranks of K systems ranked jointly on the same items must
          sum to K(K+1)/2 (ties take the average rank).
  fbound  P,R,F [P,R,F ...]
          Macro F1 (mean of per-item F1) can never exceed the harmonic mean
          of macro P and macro R (Jensen; the harmonic mean is concave).
  counts  --n N PCT [PCT ...]
          Reconstruct the integer count behind each percentage over N items
          and list every integer that rounds to it; prints the counts so
          stated differences ("lost 220 answers") can be checked.
  digits  VALUES
          Last-digit chi-square (df 9; 5% critical 16.9). Only flags numbers
          typed by hand; random generators and real results both pass.
"""
import argparse
import math
import sys
from decimal import Decimal


def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0


def cmd_grain(a):
    bad = 0
    for s in a.values:
        v, d = float(s), decimals(s)
        unit = a.step / a.n * a.scale
        k = round(v / unit)
        ok = any(round(j * unit, d) == round(v, d) for j in (k - 1, k, k + 1) if j >= 0)
        if not ok:
            bad += 1
            near = ", ".join(f"{round(j * unit, d)}" for j in (k - 1, k, k + 1) if j >= 0)
            print(f"FAIL grain {s}: not a multiple of {unit:.6g} at {d} decimals (nearest: {near})")
    print(f"grain: {len(a.values) - bad}/{len(a.values)} achievable with N={a.n}")


def cmd_ranksum(a):
    vals = [Decimal(s) for s in a.values]
    target = Decimal(a.k * (a.k + 1)) / 2
    tol = Decimal(len(vals)) * Decimal(10) ** -max(decimals(s) for s in a.values) / 2
    total = sum(vals)
    verdict = "ok" if abs(total - target) <= tol else "FAIL ranksum"
    print(f"{verdict}: sum {total} vs {target} (rounding tolerance ±{tol})")


def cmd_fbound(a):
    bad = 0
    for t in a.triples:
        p, r, f = (float(x) for x in t.split(","))
        h = 2 * p * r / (p + r) if p + r else 0.0
        if f > h + 0.01:
            bad += 1
            print(f"FAIL fbound P={p} R={r} F={f} > H(P,R)={h:.2f}")
    print(f"fbound: {len(a.triples) - bad}/{len(a.triples)} satisfy F <= H(P,R)")


def cmd_counts(a):
    for s in a.values:
        p, d = float(s), decimals(s)
        ks = [k for k in range(math.floor(p * a.n / 100) - 2, math.ceil(p * a.n / 100) + 3)
              if 0 <= k <= a.n and round(100 * k / a.n, d) == round(p, d)]
        print(f"{s}% of {a.n}: " + (", ".join(map(str, ks)) if ks else "FAIL counts — no integer count rounds to this"))


def cmd_digits(a):
    c = [0] * 10
    for s in a.values:
        c[int(s.replace(".", "").replace("-", "")[-1])] += 1
    n = sum(c)
    chi = sum((x - n / 10) ** 2 / (n / 10) for x in c)
    flag = "FAIL digits" if chi > 16.92 else "ok"
    print(f"{flag}: last digits {c}, n={n}, chi2={chi:.1f} (df 9, 5% critical 16.9)"
          + ("  [n<50: weak test]" if n < 50 else ""))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("grain"); g.add_argument("--n", type=int, required=True)
    g.add_argument("--scale", type=float, default=100.0); g.add_argument("--step", type=float, default=1.0)
    g.add_argument("values", nargs="+"); g.set_defaults(f=cmd_grain)
    r = sp.add_parser("ranksum"); r.add_argument("--k", type=int, required=True)
    r.add_argument("values", nargs="+"); r.set_defaults(f=cmd_ranksum)
    b = sp.add_parser("fbound"); b.add_argument("triples", nargs="+"); b.set_defaults(f=cmd_fbound)
    c = sp.add_parser("counts"); c.add_argument("--n", type=int, required=True)
    c.add_argument("values", nargs="+"); c.set_defaults(f=cmd_counts)
    d = sp.add_parser("digits"); d.add_argument("values", nargs="+"); d.set_defaults(f=cmd_digits)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
