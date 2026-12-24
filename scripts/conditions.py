"""Two computations behind docs/conditions.md: the von Neumann ranks of the execution objects under the
standard coding (U1), and a criterion with a cumulative cap (U2). Plain Python, no substrate.

    python scripts/conditions.py            the tables of docs/conditions.md, as Markdown
"""
from functools import lru_cache
from itertools import permutations


# ---- U1: ranks under the standard coding -----------------------------------------------------
# Sets are frozensets; the natural number k is the von Neumann ordinal {0, ..., k-1}; the pair (x, y)
# is Kuratowski's {{x}, {x, y}}; a sequence <e1, ..., en> is the function {(1, e1), ..., (n, en)};
# a predicate tau on omega x C is its graph, a set of pairs ((omega, C), b).

def fs(*xs):
    return frozenset(xs)


@lru_cache(maxsize=None)
def rank(s):
    """The von Neumann rank: 0 for the empty set, else the least ordinal above the ranks of its members."""
    return 0 if not s else max(rank(y) + 1 for y in s)


def nat(k):
    s = fs()
    for _ in range(k):
        s = s | fs(s)
    return s


def pair(x, y):
    return fs(fs(x), fs(x, y))


def sequence(es):
    return fs(*(pair(nat(i + 1), e) for i, e in enumerate(es)))


A, B = nat(0), nat(1)                 # the elements of X
X = fs(A, B)
OMEGA = fs(pair(A, B))                # a specification: one admissible transition of R ⊆ X × X
TRUE = nat(1)


def ranks(lengths=(1, 2, 5, 8)):
    """For each length n: the offsets of rho(C), rho(omega) and a lower bound of rho(tau) above rho(X),
    for C = <a, ..., a>. The bound is the rank of the entry ((omega, C), true) plus one: tau is a set that
    contains that entry, and its graph over every context only raises its rank."""
    rows = []
    for n in lengths:
        C = sequence([A] * n)
        entry = pair(pair(OMEGA, C), TRUE)
        rows.append((n, rank(C) - rank(X), rank(OMEGA) - rank(X), rank(entry) + 1 - rank(X)))
    return rows


# ---- U2: a criterion with a cumulative cap -----------------------------------------------------

CAP = 20_000
CANDIDATES = (12_000, 9_000, 8_000)


def tau(C, e):
    """Admit transfer e after the transfers C to the same recipient while the total stays within the cap."""
    return sum(C) + e <= CAP


def sequential(order):
    """Axiom 0: one admission at a time, each candidate judged on the record as it stands."""
    C = []
    for e in order:
        if tau(C, e):
            C.append(e)
    return tuple(sorted(C, reverse=True))


def set_operator(C=frozenset()):
    """F(C) = C ∪ {e : tau(C, e)}, iterated to its fixed point: every candidate judged against the same C."""
    while True:
        F = C | {e for e in CANDIDATES if e not in C and tau(sorted(C), e)}
        if F == C:
            return C
        C = F


def cap_example():
    ends = {}
    for order in permutations(CANDIDATES):
        ends.setdefault(sequential(order), []).append(order)
    F = set_operator()
    return {
        "non_monotone": tau([], 9_000) and not tau([12_000], 9_000),
        "sequential_ends": {end: len(orders) for end, orders in sorted(ends.items(), reverse=True)},
        "set_operator_fixed_point": tuple(sorted(F, reverse=True)),
        "set_operator_total": sum(F),
    }


def main():
    print("| length of C | ρ(C) | ρ(ωτ) | ρ(τ) at least |")
    print("|---|---|---|---|")
    for n, c, o, t in ranks():
        print(f"| {n} | ρ(X)+{c} | ρ(X)+{o} | ρ(X)+{t} |")
    print()
    r = cap_example()
    print("| order of admission | admitted |")
    print("|---|---|")
    for end, k in r["sequential_ends"].items():
        print(f"| {k} of the 6 orders | {', '.join(f'{e:,}' for e in end)} |")
    print()
    print(f"set operator: fixed point {', '.join(f'{e:,}' for e in r['set_operator_fixed_point'])}, "
          f"total {r['set_operator_total']:,}")


if __name__ == "__main__":
    main()
