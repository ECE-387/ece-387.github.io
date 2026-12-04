"""
Lab 3, Part A: Python containers.

Complete each function (look for TODO). Run the file to check your work:

    python3 lab3_containers.py

Every function has a docstring that says what it must return. The unit table below is
the same one used in the Risk game of Part C.
"""

# name -> (cost in coins, health points, hit threshold)
STATS = {
    "Footman": (1, 1, 5),
    "Archer": (2, 1, 4),
    "Knight": (3, 2, 3),
    "Siege Machine": (10, 3, 3),
}


# ---------------------------------------------------------------- lists
def count_units(army: list) -> dict:
    """
    army is a list of unit names, e.g. ["Footman", "Archer", "Footman"].
    Return a dict that maps each name to how many times it appears: {"Footman": 2, "Archer": 1}.
    """
    # TODO: loop over army; use dict.get(key, 0) + 1 (no collections.Counter)
    pass  # <- replace this line with your code


def total_cost(army: list) -> int:
    """Return the total cost in coins of all units in army, looking costs up in STATS."""
    # TODO: one line with sum() and a generator or list comprehension
    pass  # <- replace this line with your code


def strongest_first(army: list) -> list:
    """
    Return a NEW list with the units sorted by health, highest first. Ties keep alphabetical order.
    The original list must not change.
    """
    # TODO: sorted(..., key=lambda name: (-health, name))
    pass  # <- replace this line with your code


def slices(units: list) -> tuple:
    """
    Return a tuple (first_three, last_two, every_other, reversed_copy) of slices of units.
    Use slicing only: units[a:b], units[-2:], units[::2], units[::-1].
    """
    # TODO
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- tuples
def cheapest(stats: dict) -> tuple:
    """
    Return the tuple (name, cost) of the cheapest unit type in stats.
    Hint: min(stats, key=...) returns the key with the smallest value of key(...).
    """
    # TODO
    pass  # <- replace this line with your code


def unpack(unit_stats: tuple) -> str:
    """
    unit_stats is a (cost, health, threshold) tuple. Unpack it into three variables
    and return the string "cost=1 health=1 hits on 5+" (with the real numbers).
    """
    # TODO: cost, health, threshold = unit_stats
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- dicts and comprehensions
def cost_per_health(stats: dict) -> dict:
    """Return {name: cost / health} for every unit in stats, as a dict comprehension."""
    # TODO
    pass  # <- replace this line with your code


def alive_healths(healths: list) -> list:
    """Return only the health values that are greater than 0, as a list comprehension."""
    # TODO
    pass  # <- replace this line with your code


def rank_by_threshold(stats: dict) -> list:
    """
    Return the unit names sorted from easiest hit (lowest threshold) to hardest.
    If two units have the same threshold, the more expensive one comes first.
    """
    # TODO: sorted(stats, key=lambda n: (threshold, -cost))
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- sets, zip, enumerate
def unit_types_missing(army: list, stats: dict) -> set:
    """Return the set of unit types in stats that do NOT appear in army."""
    # TODO: use set operations (-)
    pass  # <- replace this line with your code


def label(names: list, healths: list) -> list:
    """
    Pair each name with its health using zip() and return strings like "1: Knight (2 hp)",
    numbering from 1 with enumerate(..., start=1).
    """
    # TODO
    pass  # <- replace this line with your code


# ======================================================================= self-check
def _check(name, fn):
    try:
        fn()
        print(f"PASS  {name}")
        return 1
    except Exception as e:  # noqa: BLE001
        print(f"FAIL  {name}: {e!r}")
        return 0


def run_checks():
    army = ["Archer", "Footman", "Knight", "Footman"]

    def t_count():
        assert count_units(army) == {"Archer": 1, "Footman": 2, "Knight": 1}
        assert count_units([]) == {}

    def t_cost():
        assert total_cost(army) == 2 + 1 + 3 + 1

    def t_sorted():
        before = list(army)
        assert strongest_first(army) == ["Knight", "Archer", "Footman", "Footman"]
        assert army == before, "the original list was changed"

    def t_slices():
        r = slices([1, 2, 3, 4, 5, 6])
        assert r == ([1, 2, 3], [5, 6], [1, 3, 5], [6, 5, 4, 3, 2, 1]), r

    def t_cheapest():
        assert cheapest(STATS) == ("Footman", 1)

    def t_unpack():
        assert unpack((1, 1, 5)) == "cost=1 health=1 hits on 5+"

    def t_cph():
        d = cost_per_health(STATS)
        assert d["Knight"] == 1.5 and d["Siege Machine"] == 10 / 3 and len(d) == 4

    def t_alive():
        assert alive_healths([2, 0, 1, 0, 3]) == [2, 1, 3]

    def t_rank():
        assert rank_by_threshold(STATS) == ["Siege Machine", "Knight", "Archer", "Footman"]

    def t_missing():
        assert unit_types_missing(army, STATS) == {"Siege Machine"}

    def t_label():
        assert label(["Knight", "Archer"], [2, 1]) == ["1: Knight (2 hp)", "2: Archer (1 hp)"]

    tests = [("count_units", t_count), ("total_cost", t_cost), ("strongest_first", t_sorted),
             ("slices", t_slices), ("cheapest", t_cheapest), ("unpack", t_unpack),
             ("cost_per_health", t_cph), ("alive_healths", t_alive), ("rank_by_threshold", t_rank),
             ("unit_types_missing", t_missing), ("label", t_label)]
    passed = sum(_check(n, f) for n, f in tests)
    print(f"\n{passed}/{len(tests)} checks passed")


if __name__ == "__main__":
    run_checks()
