"""
Lab 3, Part C: Simplified Risk, written with containers and NumPy (no classes).

Two armies fight until one is wiped out. An army is stored as TWO parallel NumPy arrays:

    kinds   array of unit-type names, e.g. ["Footman", "Knight", "Footman", ...]
    health  array of the same length with the remaining health of each unit

so unit number i is (kinds[i], health[i]). Boolean masks pick out all units of one type:
    kinds == "Knight"           ->  True where the unit is a Knight

Rules (same as the original lab):
  * Budget 30 coins. Units are recruited at random until the budget cannot buy anything.
  * At most 2 Siege Machines per army.
  * A unit hits when a die roll is >= its hit threshold. Siege Machines roll two dice.
  * Each turn the attacker uses ONE unit type, cycling Siege Machine -> Archer -> Knight -> Footman.
  * Hits are applied one at a time to random living units of the defender. Dead units are removed.

Run:  python3 lab3_risk.py            (random game)
      python3 lab3_risk.py --seed 1   (repeatable game; used for grading)
"""
import argparse
import itertools

import numpy as np

# name -> (cost, health, hit threshold, dice rolled per attack)
STATS = {
    "Footman": (1, 1, 5, 1),
    "Archer": (2, 1, 4, 1),
    "Knight": (3, 2, 3, 1),
    "Siege Machine": (10, 3, 3, 2),
}
ATTACK_ORDER = ["Siege Machine", "Archer", "Knight", "Footman"]
MAX_SIEGE = 2


def recruit(budget: int, rng: np.random.Generator) -> tuple:
    """
    Recruit random units until no unit type can be bought any more.
    Return (kinds, health) as two NumPy arrays.

    Loop while some unit is affordable:
      * affordable = names in STATS whose cost <= remaining budget
      * remove "Siege Machine" from the choices if you already have MAX_SIEGE of them
      * pick one with rng.choice(list_of_names), append its name and its starting health to
        two Python lists, and subtract its cost from the budget
    Convert the two lists with np.array(...) at the end (health with dtype=int).
    """
    # TODO
    pass  # <- replace this line with your code


def composition(kinds: np.ndarray) -> dict:
    """Return {name: count} for each unit type in ATTACK_ORDER, including types with a count of 0."""
    # TODO: (kinds == name).sum() for each name, in a dict comprehension
    pass  # <- replace this line with your code


def attack(kinds: np.ndarray, health: np.ndarray, unit_type: str, rng: np.random.Generator) -> int:
    """
    Return the total number of hits scored by all living units of unit_type.

      1. mask = (kinds == unit_type) & (health > 0);  n = mask.sum()
      2. look up the threshold and the number of dice in STATS
      3. rolls = rng.integers(1, 7, size=(n, dice))     one row per unit, one column per die
      4. hits = (rolls >= threshold).sum()
    """
    # TODO
    pass  # <- replace this line with your code


def take_damage(health: np.ndarray, hits: int, rng: np.random.Generator) -> np.ndarray:
    """
    Apply `hits` points of damage, one at a time, each to a random LIVING unit. Modify and
    return health (a NumPy array).

      for _ in range(hits):
          alive = np.flatnonzero(health > 0)      # indices of the living units
          if alive.size == 0: break
          i = rng.choice(alive)
          health[i] -= 1
    """
    # TODO
    pass  # <- replace this line with your code


def remove_dead(kinds: np.ndarray, health: np.ndarray) -> tuple:
    """Return (kinds, health) with the units whose health is 0 removed. Use one boolean mask for both."""
    # TODO
    pass  # <- replace this line with your code


def describe(name: str, kinds: np.ndarray) -> str:
    c = composition(kinds)
    return f"{name}: " + ", ".join(f"{n}={c[n]}" for n in ATTACK_ORDER)


def play(budget: int = 30, seed=None) -> str:
    """Play one game and return "user" or "computer" (the winner)."""
    rng = np.random.default_rng(seed)
    armies = {"user": recruit(budget, rng), "computer": recruit(budget, rng)}
    print(describe("user    ", armies["user"][0]))
    print(describe("computer", armies["computer"][0]))

    # itertools.cycle gives the unit types one after another, forever
    next_type = {"user": itertools.cycle(ATTACK_ORDER), "computer": itertools.cycle(ATTACK_ORDER)}
    order = ["user", "computer"]
    turn = 0
    while True:
        attacker, defender = order[turn % 2], order[(turn + 1) % 2]
        unit_type = next(next_type[attacker])
        a_kinds, a_health = armies[attacker]
        d_kinds, d_health = armies[defender]

        # TODO: hits = attack(...); d_health = take_damage(...); armies[defender] = remove_dead(...)
        pass  # <- replace this line with your code

        print(f"turn {turn + 1:3d}: {attacker:8s} attacks with {unit_type:13s} -> {hits} hit(s); "
              f"{defender} has {len(armies[defender][0])} unit(s) left")
        if len(armies[defender][0]) == 0:
            print(f"\n{attacker} wins!")
            print(describe(attacker, armies[attacker][0]))
            return attacker
        turn += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=None, help="random seed for a repeatable game")
    args = parser.parse_args()
    play(seed=args.seed)


if __name__ == "__main__":
    main()
