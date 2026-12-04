"""
Lab 3, Part B: NumPy.

Complete each function (look for TODO) using NumPy operations, NOT Python loops.
Run the file to check your work:

    python3 lab3_numpy.py

Several of these are exactly the operations you will use on LiDAR scans (Lab 8) and
occupancy maps (Lab 9).
"""
import numpy as np


# ---------------------------------------------------------------- creating arrays, shape
def make_arrays() -> tuple:
    """
    Return (a, b, c) where
      a: a 3x4 array of zeros (float)
      b: the integers 0..11 as a 3x4 array (use np.arange and reshape)
      c: 5 evenly spaced values from 0 to 1 inclusive (np.linspace)
    """
    # TODO
    pass  # <- replace this line with your code


def describe(a: np.ndarray) -> tuple:
    """Return (number of dimensions, shape, total number of elements) of a."""
    # TODO: a.ndim, a.shape, a.size
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- indexing and slicing
def pieces(m: np.ndarray) -> tuple:
    """
    m is a 2-D array. Return (second_row, last_column, center_block) where
    center_block is m without its first/last row and first/last column (m[1:-1, 1:-1]).
    """
    # TODO
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- boolean masks
def clean_ranges(ranges: np.ndarray, r_min: float, r_max: float) -> np.ndarray:
    """
    A LiDAR scan contains 'inf' or 'nan' where there was no return, and values outside
    [r_min, r_max]. Return only the valid ranges (finite and r_min <= r <= r_max).
    Combine conditions with & and parentheses; do not use a loop.
    """
    # TODO: np.isfinite(ranges) & (ranges >= r_min) & (ranges <= r_max)
    pass  # <- replace this line with your code


def classify_map(m: np.ndarray) -> np.ndarray:
    """
    m holds map pixels: 0 = wall, 254 = free, anything else = unknown.
    Return a COPY where walls are 100, free space is 0 and unknown is 50.
    (Same idea as map_plotter.py in Lab 9.) Do not modify m.
    """
    # TODO: start from np.full(m.shape, 50); then assign with boolean masks
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- vectorized math
def polar_to_xy(ranges: np.ndarray, angles: np.ndarray) -> np.ndarray:
    """
    Convert LiDAR readings (range r, angle a in radians) to x = r cos a, y = r sin a.
    Return an (N, 2) array whose first column is x and second column is y (np.column_stack).
    """
    # TODO
    pass  # <- replace this line with your code


def wrap_angle(a: np.ndarray) -> np.ndarray:
    """Wrap angles (radians) into [-pi, pi). Works on a whole array. Hint: (a + pi) % (2 pi) - pi."""
    # TODO
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- aggregates and axes
def column_stats(m: np.ndarray) -> tuple:
    """Return (mean of each column, index of the largest value in each row). Use the axis argument."""
    # TODO: m.mean(axis=0), m.argmax(axis=1)
    pass  # <- replace this line with your code


def normalize_columns(m: np.ndarray) -> np.ndarray:
    """
    Subtract each column's mean and divide by its standard deviation (z-score).
    Use broadcasting: an (N, 3) array minus a (3,) array works without a loop.
    """
    # TODO
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- fitting
def fit_line(points: np.ndarray) -> tuple:
    """
    points is (N, 2) with columns x and y. Fit y = m*x + b by least squares with np.polyfit
    and return (m, b). This is how Lab 8 finds a wall.
    """
    # TODO: np.polyfit(x, y, 1)
    pass  # <- replace this line with your code


# ---------------------------------------------------------------- random numbers
def roll_hits(n_dice: int, threshold: int, rng: np.random.Generator) -> int:
    """
    Roll n_dice six-sided dice at once (rng.integers(1, 7, size=n_dice)) and return how many
    rolls are >= threshold. A comparison gives a boolean array, and its sum counts the True values.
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
    def t_make():
        a, b, c = make_arrays()
        assert a.shape == (3, 4) and a.sum() == 0
        assert b.shape == (3, 4) and b[2, 3] == 11
        assert np.allclose(c, [0, 0.25, 0.5, 0.75, 1.0])

    def t_describe():
        assert describe(np.zeros((2, 5))) == (2, (2, 5), 10)

    def t_pieces():
        m = np.arange(20).reshape(4, 5)
        row, col, block = pieces(m)
        assert list(row) == [5, 6, 7, 8, 9] and list(col) == [4, 9, 14, 19]
        assert block.shape == (2, 3) and block[0, 0] == 6

    def t_clean():
        r = np.array([np.inf, 0.05, 0.5, np.nan, 2.0, 5.0])
        assert list(clean_ranges(r, 0.12, 3.5)) == [0.5, 2.0]

    def t_map():
        m = np.array([[0, 254], [205, 0]])
        assert classify_map(m).tolist() == [[100, 0], [50, 100]]
        assert m.tolist() == [[0, 254], [205, 0]], "input was modified"

    def t_polar():
        xy = polar_to_xy(np.array([1.0, 2.0]), np.array([0.0, np.pi / 2]))
        assert xy.shape == (2, 2) and np.allclose(xy, [[1, 0], [0, 2]], atol=1e-9)

    def t_wrap():
        assert np.allclose(wrap_angle(np.array([0.0, 3 * np.pi / 2, -3 * np.pi / 2, 2 * np.pi])),
                           [0.0, -np.pi / 2, np.pi / 2, 0.0])

    def t_cols():
        m = np.array([[1.0, 5.0], [3.0, 2.0]])
        mean, arg = column_stats(m)
        assert np.allclose(mean, [2.0, 3.5]) and list(arg) == [1, 0]

    def t_norm():
        z = normalize_columns(np.array([[1.0, 10.0], [3.0, 30.0], [5.0, 50.0]]))
        assert np.allclose(z.mean(axis=0), 0) and np.allclose(z.std(axis=0), 1)

    def t_fit():
        x = np.linspace(0, 1, 20)
        m, b = fit_line(np.column_stack((x, 0.5 * x + 0.3)))
        assert abs(m - 0.5) < 1e-9 and abs(b - 0.3) < 1e-9

    def t_hits():
        rng = np.random.default_rng(0)
        assert roll_hits(0, 3, rng) == 0
        assert roll_hits(1000, 1, rng) == 1000          # every die is >= 1
        assert roll_hits(1000, 7, rng) == 0             # no die is >= 7
        n = roll_hits(6000, 4, np.random.default_rng(1))
        assert 2700 < n < 3300, n                       # about half of the rolls

    tests = [("make_arrays", t_make), ("describe", t_describe), ("pieces", t_pieces),
             ("clean_ranges", t_clean), ("classify_map", t_map), ("polar_to_xy", t_polar),
             ("wrap_angle", t_wrap), ("column_stats", t_cols), ("normalize_columns", t_norm),
             ("fit_line", t_fit), ("roll_hits", t_hits)]
    passed = sum(_check(n, f) for n, f in tests)
    print(f"\n{passed}/{len(tests)} checks passed")


if __name__ == "__main__":
    run_checks()
