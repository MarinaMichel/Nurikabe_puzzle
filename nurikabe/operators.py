from itertools import accumulate
from grid import land, water

SELECTIONS = ("tournament", "roulette", "rank")
CROSSOVERS = ("uniform", "one_point", "two_point", "none")
MUTATIONS = ("bit_flip", "swap", "adaptive")
SURVIVORS = ("generational", "mu_plus_lambda")


def make_selector(kind, scores, rng, tournament_size=4):
    size = len(scores)
    if kind == "tournament":
        k = min(tournament_size, size)
        return lambda: min(rng.sample(range(size), k), key=scores.__getitem__)
    if kind == "roulette":
        worst = max(scores)
        weights = [worst - s + 1 for s in scores]
    elif kind == "rank":
        weights = [0] * size
        for rank, i in enumerate(sorted(range(size), key=scores.__getitem__)):
            weights[i] = size - rank
    else:
        raise ValueError(f"Unknown selection: {kind}")
    cumulative = list(accumulate(weights))
    indices = range(size)
    return lambda: rng.choices(indices, cum_weights=cumulative)[0]


def crossover(p1, p2, kind, rate, rng):
    n = len(p1)
    if kind not in CROSSOVERS:
        raise ValueError(f"Unknown crossover: {kind}")
    if kind == "none" or n < 2 or rng.random() > rate:
        return p1[:], p2[:]
    if kind == "uniform":
        c1, c2 = [], []
        for g1, g2 in zip(p1, p2):
            if rng.random() < 0.5:
                c1.append(g1); c2.append(g2)
            else:
                c1.append(g2); c2.append(g1)
        return c1, c2
    if kind == "two_point" and n >= 3:
        a, b = sorted(rng.sample(range(1, n), 2))
        return p1[:a] + p2[a:b] + p1[b:], p2[:a] + p1[a:b] + p2[b:]
    cut = rng.randint(1, n - 1)
    return p1[:cut] + p2[cut:], p2[:cut] + p1[cut:]


def mutate(chromosome, kind, rate, rng, boost=1.0):
    child = chromosome[:]
    if kind == "bit_flip":
        return [1 - g if rng.random() < rate else g for g in child]
    if kind == "adaptive":
        p = min(rate * boost, 0.5)
        return [1 - g if rng.random() < p else g for g in child]
    if kind == "swap":
        for _ in range(sum(rng.random() < rate for _ in child)):
            lands = [i for i, g in enumerate(child) if g == land]
            waters = [i for i, g in enumerate(child) if g == water]
            if lands and waters:
                i, j = rng.choice(lands), rng.choice(waters)
                child[i], child[j] = child[j], child[i]
        return child
    raise ValueError(f"Unknown mutation: {kind}")
