import random
from operators import make_selector, crossover, mutate, CROSSOVERS, MUTATIONS, SELECTIONS
from genetic import genetic_algorithm
from memetic import memetic_algorithm
from grid import create_grid, place_clues


def test_selectors_return_valid_indices_and_prefer_good_scores():
    rng = random.Random(1)
    scores = [50, 40, 30, 20, 10, 0]
    for kind in SELECTIONS:
        pick = make_selector(kind, scores, rng)
        picks = [pick() for _ in range(600)]
        assert all(0 <= i < len(scores) for i in picks)
        assert sum(i >= 3 for i in picks) > 300


def test_crossover_keeps_length_and_genes():
    rng = random.Random(2)
    p1, p2 = [0] * 12, [1] * 12
    for kind in CROSSOVERS:
        c1, c2 = crossover(p1, p2, kind, 1.0, rng)
        assert len(c1) == len(c2) == 12
        assert sum(c1) + sum(c2) == 12
    assert crossover(p1, p2, "none", 1.0, rng) == (p1, p2)


def test_mutation_keeps_length_and_binary_genes():
    rng = random.Random(3)
    chromosome = [0, 1] * 8
    for kind in MUTATIONS:
        child = mutate(chromosome, kind, 0.3, rng, boost=2)
        assert len(child) == 16 and set(child) <= {0, 1}


def test_swap_mutation_keeps_land_count():
    rng = random.Random(4)
    chromosome = [0, 1, 1, 0, 0, 0, 1, 0]
    for _ in range(50):
        assert sum(mutate(chromosome, "swap", 0.5, rng)) == sum(chromosome)


def test_every_option_combination_runs():
    clues = {(0, 0): 2, (3, 3): 3}
    for selection in SELECTIONS:
        for cross in CROSSOVERS:
            grid = place_clues(create_grid(4, 4), clues)
            ok, board, stats = genetic_algorithm(
                grid, clues, population_size=12, generations=4, max_restarts=1, seed=0,
                selection=selection, crossover=cross, mutation="swap",
                survivors="mu_plus_lambda")
            assert len(stats["history"]["best"]) >= 1


def test_history_matches_generations_and_never_worsens():
    clues = {(3, 3): 4, (0, 0): 4, (3, 1): 1}
    grid = place_clues(create_grid(4, 4), clues)
    _, _, stats = memetic_algorithm(grid, clues, seed=5, generations=8, population_size=20)
    history = stats["history"]
    assert len(history["best"]) == len(history["mean"]) == stats["iterations"]
    assert history["best_so_far"] == sorted(history["best_so_far"], reverse=True)


def test_unknown_option_is_rejected():
    clues = {(0, 0): 2}
    grid = place_clues(create_grid(3, 3), clues)
    try:
        genetic_algorithm(grid, clues, selecton="rank")
    except TypeError:
        return
    raise AssertionError("typo in an option name was accepted")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("All operator tests passed")
