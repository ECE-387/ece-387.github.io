# 🔬 Lab3: Python Containers and NumPy

## 📌 Objectives

- Students should be able to read and write small Python classes at the level needed for ROS 2: object variables (`self.x`), methods, the constructor, and creating and using an object.
- Students should be able to choose and use Python's built-in containers (lists, tuples, dictionaries and sets), including slicing, sorting with a `key`, comprehensions, `zip` and `enumerate`.
- Students should be able to create and reshape NumPy arrays, index and slice them, and select elements with boolean masks.
- Students should be able to replace Python loops with vectorized NumPy operations, broadcasting and the `axis` argument.
- Students should be able to apply these tools to robot data: convert LiDAR readings to points, classify map pixels, and fit a line.

---

## 📜 Overview

The rest of this course is Python, and nearly all of it is **containers and NumPy**: a ROS message holds lists, a LiDAR scan is an array of 360 ranges, a map is a 2-D array, and a list of waypoints is a list of tuples. You will also *use* classes constantly, because every ROS 2 node is a class, but you will almost never *design* one with inheritance hierarchies.

This lab therefore has three parts:

| Part | Topic | What it prepares |
|---|---|---|
| 0 | Classes: just what you need | Reading every node in Labs 4 to 11 |
| A | Containers | Waypoint lists, message fields, parameter dicts |
| B | NumPy | LiDAR (Lab 8), maps (Lab 9), camera images (Lab 10), AprilTags (Lab 11) |
| C | Simplified Risk game | Putting A and B together on a small game |

```{note}
The earlier version of this lab built the Risk game with a class hierarchy (`Unit`, `Footman`, `Archer`, ...). Here, the same game is written with dictionaries and NumPy arrays, so you practice the tools you need later instead.
```

---

## 🧩 Part 0: Classes in One Page

You do not need to design class hierarchies in this course, but you must be able to read this:

```python
class Robot:
    wheel_radius = 0.033              # class variable: shared by every Robot

    def __init__(self, name):         # constructor: runs when you write Robot("r1")
        self.name = name              # object variables: each Robot has its own copy
        self.x = 0.0
        self.y = 0.0

    def move(self, dx, dy):           # method: a function that belongs to the object
        self.x += dx
        self.y += dy

    def position(self):
        return (self.x, self.y)


r1 = Robot("r1")                      # create an object (an instance)
r2 = Robot("r2")
r1.move(1.0, 2.0)                     # call a method; Python passes r1 as `self`
print(r1.position(), r2.position())   # (1.0, 2.0) (0.0, 0.0): two independent objects
print(Robot.wheel_radius)             # class variable, read through the class
```

The vocabulary, in plain words:

- **Object variable (`self.x`)**: data stored *in one particular object*. Inside the class you always write `self.`, outside you write `r1.x`.
- **Method**: a function defined inside the class. The first parameter is always `self`, and you do not pass it yourself.
- **`__init__`**: the constructor. It sets up the object's variables.
- **Class variable**: one value shared by the class, such as `StopDetector.FOCAL` in Lab 10.

Every ROS 2 node follows the same pattern, and you will **copy** this pattern, not invent it:

```python
class MyNode(Node):                   # "(Node)" means: my node gets all the features of a ROS node
    def __init__(self):
        super().__init__("my_node")   # first line: let the ROS Node set itself up
        self.count = 0                # object variable shared by all callbacks
        self.timer = self.create_timer(0.1, self.tick)

    def tick(self):                   # callback method
        self.count += 1
```

That is all you need to know about inheritance: the `(Node)` and `super().__init__()` lines are boilerplate, and `self.count` is how callbacks share data.

🧪 **Check yourself** (answer in a comment at the top of your `lab3_risk.py`, 1 to 2 sentences each):

1. In the `Robot` example, why does `r2.position()` still print `(0.0, 0.0)` after `r1.move(1.0, 2.0)`?
2. What would go wrong in `MyNode` if you wrote `count = 0` instead of `self.count = 0` inside `__init__`?
3. Why do callbacks use `self.something` to remember values between calls instead of ordinary local variables?

---

## 🛠 Setup

1. Go to your local repository and create a fresh `lab3` directory. If you already have one, move it away first (do **not** use `rm -rf` on a directory you have not looked at):

    ```bash
    cd ~/master_ws/src/ece387-yourname
    mv lab3 lab3_old 2>/dev/null
    mkdir lab3 && cd lab3
    touch COLCON_IGNORE
    ```
    `COLCON_IGNORE` tells ROS 2's build tool to skip this directory in later labs.

1. Download the three files and save them in `lab3`, removing the `_new` from each name:
    - [`lab3_containers_new.py`](../files/lab3_containers_new.py) → `lab3_containers.py`
    - [`lab3_numpy_new.py`](../files/lab3_numpy_new.py) → `lab3_numpy.py`
    - [`lab3_risk_new.py`](../files/lab3_risk_new.py) → `lab3_risk.py`

1. Open the project in VS Code:
    ```bash
    code .
    ```

1. Run a file to see the status of its checks. Right now everything fails, which is expected:
    ```bash
    python3 lab3_containers.py
    ```

---

## 🔷 Part A: Containers

Open `lab3_containers.py` and complete the `TODO`s, one function at a time. After each function, run the file and watch its line turn from `FAIL` to `PASS`.

| Container | Syntax | Use it when | You practice it in |
|---|---|---|---|
| list | `[1, 2, 3]` | an ordered, changeable sequence | `count_units`, `total_cost`, `slices`, `alive_healths` |
| tuple | `(1, 2, 3)` | a fixed group of values, e.g. `(x, y, theta)` | `cheapest`, `unpack` |
| dict | `{"a": 1}` | look-up by name | `count_units`, `cost_per_health`, `rank_by_threshold` |
| set | `{1, 2, 3}` | membership and "what is missing?" | `unit_types_missing` |

Things to learn along the way:

- **Slicing** `a[start:stop:step]`: `a[:3]`, `a[-2:]`, `a[::2]`, `a[::-1]`. The stop index is excluded.
- **`sorted(items, key=...)`** returns a new list and leaves the original unchanged. `list.sort()` changes the list in place. A key that returns a tuple sorts by several criteria, and `-x` reverses a number.
- **Comprehensions** build containers in one line: `[h for h in healths if h > 0]` and `{k: v / 2 for k, v in d.items()}`.
- **`zip` and `enumerate`**: `for i, (name, hp) in enumerate(zip(names, healths), start=1)`.
- **Unpacking**: `cost, health, threshold = stats` and `for name, (cost, health, _) in d.items()`.
- **References**: assigning a list to another variable does **not** copy it (`b = a` makes both names point to the same list). Use `a.copy()` or `list(a)`. This causes real bugs in ROS callbacks.

Try these in a Python prompt (`python3`) to see the difference:

```python
>>> a = [1, 2, 3]
>>> b = a
>>> b.append(4)
>>> a
>>> c = list(a)
>>> c.append(5)
>>> a
```

---

## 🔷 Part B: NumPy

Open `lab3_numpy.py`. **Do not write `for` loops**: every function can be written with NumPy operations in one to three lines. Many of these are used again later:

| Function | The operation | Used again in |
|---|---|---|
| `make_arrays`, `describe` | `zeros`, `arange`, `reshape`, `linspace`, `.shape`, `.ndim` | everywhere |
| `pieces` | slicing: `m[1]`, `m[:, -1]`, `m[1:-1, 1:-1]` | images (Labs 10, 11) |
| `clean_ranges` | boolean mask with `&` and `np.isfinite` | LiDAR (Lab 8) |
| `classify_map` | assign with masks: `out[m == 0] = 100` | occupancy map (Lab 9, `map_plotter.py`) |
| `polar_to_xy` | `np.cos`, `np.sin`, `np.column_stack` | LiDAR (Lab 8) |
| `wrap_angle` | `%` on a whole array | yaw errors (Labs 6, 7) |
| `column_stats` | `mean(axis=0)`, `argmax(axis=1)` | data analysis |
| `normalize_columns` | broadcasting `(N, 3) - (3,)` | data analysis |
| `fit_line` | `np.polyfit(x, y, 1)` | walls (Lab 8) |
| `roll_hits` | `rng.integers`, comparison gives booleans, `.sum()` | the game in Part C |

Key ideas:

- **Shape and `axis`**: for an array of shape `(rows, cols)`, `axis=0` collapses the rows (one result per column) and `axis=1` collapses the columns (one result per row).
- **Boolean masks**: `m > 3` is an array of `True`/`False`. Use it as an index (`m[m > 3]`), as an assignment target (`m[m > 3] = 0`), or sum it to count (`(m > 3).sum()`). Combine masks with `&`, `|`, `~` and **parentheses**: `(a > 1) & (a < 5)`.
- **Broadcasting**: NumPy stretches the smaller array to fit, so `m - m.mean(axis=0)` subtracts each column's mean from that column.
- **Views vs copies**: a slice is a *view* of the same memory. `b = a[1:3]; b[0] = 99` changes `a`. Use `a.copy()` when you need your own data.
- **Why vectorize?** A NumPy operation on 360 LiDAR points is typically much faster than the equivalent Python loop, and it is shorter. Time it yourself with `%timeit` in a notebook, or with `time.perf_counter()`, on an array of one million numbers: `np.sin(x)` versus `[math.sin(v) for v in x]`.

---

## 🔷 Part C: Simplified Risk, with Containers and NumPy

### The rules

Two players (**user** and **computer**) each recruit an army with a 30-coin budget and take turns attacking until one army is gone.

| Unit | Cost | Health | Hit threshold | Dice per attack |
|---|---|---|---|---|
| Footman | 1 | 1 | 5+ | 1 |
| Archer | 2 | 1 | 4+ | 1 |
| Knight | 3 | 2 | 3+ | 1 |
| Siege Machine | 10 | 3 | 3+ | 2 |

- **Recruiting:** pick random affordable unit types until you cannot afford any. At most **2 Siege Machines** per army.
- **Attacking:** the user attacks first. On each turn the attacker uses **one unit type**, in the repeating order Siege Machine → Archer → Knight → Footman. Every living unit of that type rolls its dice, and every roll that is *greater than or equal to* the unit's **hit threshold** is a hit.
- **Defending:** each hit takes one health point from a random living unit of the defender. Units at 0 health are removed. The game ends when an army is empty.

### The data

An army is **two parallel arrays**: `kinds` (the unit names) and `health` (remaining health), so unit `i` is `(kinds[i], health[i])`. A boolean mask selects groups: `kinds == "Knight"` is `True` for every Knight, and `(kinds == "Knight") & (health > 0)` selects the living ones. The unit table is a dictionary of tuples (see `STATS` in the file).

### Your tasks

Complete the `TODO`s in `lab3_risk.py`. The comments contain the steps:

1. `recruit`: loop with a list of affordable names, `rng.choice`, and two Python lists that you convert to arrays at the end.
2. `composition`: a dict comprehension with `(kinds == name).sum()`.
3. `attack`: a mask, then one call to `rng.integers(1, 7, size=(n, dice))` for **all** the dice at once, and `(rolls >= threshold).sum()`.
4. `take_damage`: `np.flatnonzero(health > 0)` and `rng.choice`.
5. `remove_dead`: a single boolean mask used on both arrays.
6. `play`: the three-line turn from the comment.

### Run it

A random game, and a repeatable one (the seed makes the random numbers identical every run, which helps while debugging):

```bash
python3 lab3_risk.py
python3 lab3_risk.py --seed 1
```

---

## 🚚 Deliverables

1. Complete the `TODO` sections in `lab3_containers.py`, `lab3_numpy.py` and `lab3_risk.py`. `lab3_containers.py` and `lab3_numpy.py` must each print `11/11 checks passed`.
1. Save the output of the three programs:
    ```bash
    python3 lab3_containers.py > containers_output.txt
    python3 lab3_numpy.py > numpy_output.txt
    python3 lab3_risk.py --seed 1 > output.txt
    ```
1. Put your answers to the three Part 0 questions in comments at the top of `lab3_risk.py`.
1. Push the three `.py` files and the three `.txt` files to your GitHub repository.
1. Submit the **Lab3** assignment on Gradescope.

---

Good luck, and enjoy coding! 🎯
