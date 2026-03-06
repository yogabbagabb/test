"""
Tests for oa/infection_simulation_2.py (Example 1, part 1, part 2, and part 3).

Semantics (from problem): New infections during a round take effect at the *start*
of the next day. So when counting infected neighbors in a round, only count cells
that were already X at the start of that round—do not count cells infected in the
same round. Implementation should use start-of-round state (e.g. defer grid
updates until after computing all infections for the round).

Run from repo root:
  pytest oa/test_infection_simulation_2.py -v

Or from oa/ (so data/example_1.txt is found):
  cd oa && pytest test_infection_simulation_2.py -v
"""

import copy
from collections import defaultdict

import pytest

from oa.infection_simulation_2 import part_1, read_grid, run_infection


def is_grid_stable(grid: list[list[str]]) -> bool:
    for row in grid:
        for space in row:
            if space == ".":
                return False
    return True


# Large D so no cell ever becomes immune in legacy / Part 2 tests.
NO_IMMUNITY_D = 999


# Example 1: T=1, day 1 grid (one X at top-left). Day 2 becomes XX./XX./...
# Full grid is infected after 2 infection steps, so state no longer changes after 2 days.
EXAMPLE_1_GRID = [
    ["X", ".", "."],
    [".", ".", "."],
    [".", ".", "."],
]
EXAMPLE_1_T = 1
EXPECTED_DAYS_EXAMPLE_1 = 2


class TestExample1:
    """Example 1: T=1, 3x3 with single X at (0,0); days until grid no longer changes."""

    def test_part_1_example_1_with_constructed_grid(self) -> None:
        """Part 1 with Example 1 grid (in-memory): days until state no longer changes."""
        grid = copy.deepcopy(EXAMPLE_1_GRID)
        days = part_1(grid, EXAMPLE_1_T, NO_IMMUNITY_D)
        assert days == EXPECTED_DAYS_EXAMPLE_1, (
            f"Expected {EXPECTED_DAYS_EXAMPLE_1} days for Example 1 (T=1, single X 3x3), got {days}"
        )

    def test_after_one_round_grid_matches_day_2(self) -> None:
        """After one infection step, grid should be XX. / XX. / ... (day 2 state)."""
        grid = copy.deepcopy(EXAMPLE_1_GRID)
        grid = run_infection(grid, EXAMPLE_1_T, NO_IMMUNITY_D, defaultdict(int), 0)
        expected_day2 = [
            ["X", "X", "."],
            ["X", "X", "."],
            [".", ".", "."],
        ]
        assert grid == expected_day2, f"After 1 round expected {expected_day2}, got {grid}"

    def test_after_two_rounds_grid_fully_infected(self) -> None:
        """After two infection steps, grid should be all X."""
        grid = copy.deepcopy(EXAMPLE_1_GRID)
        grid = run_infection(grid, EXAMPLE_1_T, NO_IMMUNITY_D, defaultdict(int), 0)
        grid = run_infection(grid, EXAMPLE_1_T, NO_IMMUNITY_D, defaultdict(int), 0)
        assert is_grid_stable(grid), "Grid should be fully infected after 2 rounds"

    def test_part_1_example_1_from_file(self) -> None:
        """Part 1 with Example 1 loaded from data/example_1.txt (run from oa/)."""
        import os

        if not os.path.isfile("data/example_1.txt"):
            pytest.skip("data/example_1.txt not found (run tests from oa/ or create data there)")
        grid = read_grid(1)
        days = part_1(grid, EXAMPLE_1_T, NO_IMMUNITY_D)
        assert days == EXPECTED_DAYS_EXAMPLE_1


class TestStartOfRoundSemantics:
    """Tests that enforce: only neighbors that were X at start of round count (no same-round)."""

    def test_t2_x_dot_x_middle_row_only_middle_infected_after_one_round(self) -> None:
        """Row 0 is X.X, rows 1-2 .... With T=2, (0,1) and (1,1) get 2 neighbors at start;
        (1,2) has only (0,2) X at start so stays . — (0,1) is not X until next day."""
        grid = [
            ["X", ".", "X"],
            [".", ".", "."],
            [".", ".", "."],
        ]
        grid = run_infection(
            grid, T=2, D=NO_IMMUNITY_D, infection_date=defaultdict(int), num_days=0
        )
        expected_after_one_round = [
            ["X", "X", "X"],
            [".", "X", "."],
            [".", ".", "."],
        ]
        assert grid == expected_after_one_round, (
            "Row 1 must be .X. after one round: (1,2) has only one X neighbor at start, (0,2). "
            "If (0,1) is counted as infected in the same round, (1,2) would wrongly become X."
        )


class TestPart2ImmunePlants:
    """Part 2: grid can additionally contain 'd' (immune) plants that cannot be infected."""

    def test_immune_cell_stays_immune_when_surrounded_by_infected(self) -> None:
        """A 'd' cell fully surrounded by X cells must remain 'd' after a round."""
        grid = [
            ["X", "X", "X"],
            ["X", "d", "X"],
            ["X", "X", "X"],
        ]
        result = run_infection(
            grid, T=1, D=NO_IMMUNITY_D, infection_date=defaultdict(int), num_days=0
        )
        assert result[1][1] == "d", (
            "Immune cell must stay 'd' even when all 8 neighbors are infected (T=1)"
        )

    def test_immune_cells_do_not_count_as_infected_neighbors(self) -> None:
        """'d' cells must NOT contribute to the infected-neighbor count for spreading."""
        grid = [
            ["d", "d", "."],
            [".", ".", "."],
            [".", ".", "."],
        ]
        result = run_infection(
            grid, T=1, D=NO_IMMUNITY_D, infection_date=defaultdict(int), num_days=0
        )
        # (0,2): neighbors are (0,1)=d, (1,1)=., (1,2)=. — zero X neighbors → stays .
        # (1,0): neighbors are (0,0)=d, (0,1)=d, (2,0)=., (1,1)=. — zero X neighbors → stays .
        assert result[0][2] == ".", (
            "'d' neighbors must not count toward infection threshold; (0,2) should stay '.'"
        )
        assert result[1][0] == ".", (
            "'d' neighbors must not count toward infection threshold; (1,0) should stay '.'"
        )

    def test_is_grid_stable_with_only_x_and_immune_cells(self) -> None:
        """A grid with no '.' cells (only 'X' and 'd') should be considered stable."""
        grid = [
            ["X", "d", "X"],
            ["d", "X", "d"],
            ["X", "d", "X"],
        ]
        assert is_grid_stable(grid), (
            "Grid with only X and d cells has no uninfected plants left — must be stable"
        )

    def test_immune_cell_does_not_block_infection_of_adjacent_uninfected_cell(self) -> None:
        """A '.' cell adjacent to an X should be infected even if a 'd' cell sits between them."""
        grid = [
            ["X", "d", "."],
            [".", ".", "."],
            [".", ".", "."],
        ]
        result = run_infection(
            grid, T=1, D=NO_IMMUNITY_D, infection_date=defaultdict(int), num_days=0
        )
        # (1,0): neighbors include (0,0)=X → 1 X neighbor, T=1 → infected
        # (0,2): neighbors are (0,1)=d, (1,1)=., (1,2)=. → 0 X neighbors → stays .
        assert result[1][0] == "X", (
            "(1,0) has X at (0,0) as neighbor (T=1) and must become infected"
        )
        assert result[0][2] == ".", "(0,2) has no X neighbors (only d and .) and must stay '.'"

    def test_immune_cells_interspersed_slow_spread(self) -> None:
        """Immune 'd' cells interspersed in the grid limit infection spread correctly."""
        grid = [
            ["X", ".", "d"],
            ["d", ".", "."],
            [".", ".", "."],
        ]
        result = run_infection(
            grid, T=1, D=NO_IMMUNITY_D, infection_date=defaultdict(int), num_days=0
        )
        # (0,1): neighbors include (0,0)=X → infected
        # (1,1): neighbors include (0,0)=X → infected (start-of-round; (0,1) not yet X)
        # (1,0)=d: stays d; (0,2)=d: stays d
        assert result[0][1] == "X", "(0,1) has X neighbor at (0,0) and must become infected"
        assert result[1][1] == "X", "(1,1) has X neighbor at (0,0) and must become infected"
        assert result[1][0] == "d", "Immune cell at (1,0) must stay 'd'"
        assert result[0][2] == "d", "Immune cell at (0,2) must stay 'd'"

    def test_part_1_stable_count_ignores_immune_cells(self) -> None:
        """part_1 counts days until no '.' cells remain infectable; 'd' cells don't matter."""
        # d cells ring the only X; no . cells → already stable on day 0
        grid = [
            ["d", "d", "d"],
            ["d", "X", "d"],
            ["d", "d", "d"],
        ]
        days = part_1(grid, T=1, D=NO_IMMUNITY_D)
        assert days == 0, "Grid is already stable (no '.' cells), so 0 infection days should elapse"


class TestPart3AutoImmunity:
    """Part 3: after a plant has been infected for D days, it becomes immune ('I')."""

    def test_x_cell_converts_to_i_when_age_equals_d(self) -> None:
        """An X cell infected on day 0 must become 'I' exactly when its age reaches D."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 0
        grid = [["X", "."]]
        # age = num_days - infection_date = D - 0 = D >= D → converts
        result = run_infection(grid, T=1, D=2, infection_date=infection_date, num_days=2)
        assert result[0][0] == "I", "X cell with age == D must convert to 'I'"

    def test_x_cell_stays_x_while_age_less_than_d(self) -> None:
        """An X cell must stay 'X' while its age is strictly less than D."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 0
        grid = [["X", "."]]
        # age = 1 - 0 = 1 < D=2 → stays X
        result = run_infection(grid, T=1, D=2, infection_date=infection_date, num_days=1)
        assert result[0][0] == "X", "X cell with age < D must remain 'X'"

    def test_cell_converted_to_i_does_not_spread_infection(self) -> None:
        """A cell that converts to 'I' in the immunity phase must not spread to neighbors."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 0
        grid = [["X", "."]]
        # D=1, num_days=1: X converts to I before the spread phase → (0,1) sees no X neighbors
        result = run_infection(grid, T=1, D=1, infection_date=infection_date, num_days=1)
        assert result[0][0] == "I", "Mature X must convert to 'I' before the spread phase"
        assert result[0][1] == ".", "Neighbor of a just-converted 'I' cell must not be infected"

    def test_unconverted_x_spreads_while_mature_x_converts(self) -> None:
        """Cells not yet at age D stay X and spread; cells at age D convert to I first."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 0  # age at num_days=2: 2-0=2 >= D=2 → converts to I
        infection_date[(2, 0)] = 1  # age at num_days=2: 2-1=1 < D=2  → stays X, spreads
        grid = [
            ["X", "."],
            [".", "."],
            ["X", "."],
        ]
        result = run_infection(grid, T=1, D=2, infection_date=infection_date, num_days=2)
        assert result[0][0] == "I", "(0,0) has age==D and must become 'I'"
        assert result[2][0] == "X", "(2,0) has age < D and must stay 'X'"
        assert result[1][0] == "X", "(1,0) is adjacent to active X at (2,0) and must be infected"
        assert result[2][1] == "X", "(2,1) is adjacent to active X at (2,0) and must be infected"
        assert result[0][1] == ".", "(0,1) has no active X neighbor (only I at (0,0)) → stays '.'"

    def test_is_grid_stable_with_only_i_and_d_cells(self) -> None:
        """A grid with only 'I' and 'd' cells (no '.' or 'X') must be considered stable."""
        grid = [
            ["I", "d", "I"],
            ["d", "I", "d"],
        ]
        assert is_grid_stable(grid), (
            "Grid with no '.' cells (only I and d) must be stable — no infections possible"
        )

    def test_part_1_d1_counts_spread_round_plus_immunity_transition_round(self) -> None:
        """part_1 with D=1: days count includes both the spread round and the immunity round.

        Trace for [["X","."]], T=1, D=1:
          num_days=0: X stays X (age 0 < 1); (0,1) infected → [["X","X"]]. num_days=1.
          num_days=1: both X have age >= 1 → [["I","I"]]. num_days=2.
          num_days=2: no change → break. Returns 2.
        """
        grid = [["X", "."]]
        days = part_1(grid, T=1, D=1)
        assert days == 2, "Expected 2 days: 1 for initial spread + 1 for immunity transition"

    def test_part_1_large_d_matches_no_immunity_result(self) -> None:
        """With a very large D, part_1 must return the same result as the no-immunity case."""
        grid = copy.deepcopy(EXAMPLE_1_GRID)
        days = part_1(grid, EXAMPLE_1_T, NO_IMMUNITY_D)
        assert days == EXPECTED_DAYS_EXAMPLE_1, (
            f"With large D, expected {EXPECTED_DAYS_EXAMPLE_1} days (same as no-immunity case)"
        )


class TestPart3InfectionDateTracking:
    """Tests that immunity is based on when a cell was *actually* infected, not day 0.

    These tests catch the bug where infection_date is never updated for newly infected
    cells, causing all cells to default to infection_date=0 and convert to 'I' too early.
    """

    def test_late_infected_cell_does_not_convert_at_day_d(self) -> None:
        """A cell infected on day 5 must NOT convert at num_days=D — its age is still negative."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 5  # infected on day 5
        grid = [["X"]]
        # Old bug: defaultdict returns 0 → age = D-0 = D >= D → converts (wrong)
        # Correct:          infection_date = 5 → age = D-5 < 0 → stays X
        result = run_infection(grid, T=1, D=3, infection_date=infection_date, num_days=3)
        assert result[0][0] == "X", (
            "Cell infected on day 5 must not convert at num_days=3 (age = 3-5 = -2 < D=3)"
        )

    def test_late_infected_cell_converts_at_infection_date_plus_d(self) -> None:
        """A cell infected on day 5 must convert exactly when num_days reaches 5 + D."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 5  # infected on day 5
        grid = [["X"]]
        result = run_infection(grid, T=1, D=3, infection_date=infection_date, num_days=8)
        assert result[0][0] == "I", (
            "Cell infected on day 5 must convert at num_days=8 (age = 8-5 = 3 == D=3)"
        )

    def test_run_infection_records_infection_date_for_newly_infected_cell(self) -> None:
        """run_infection must update infection_date for cells it infects this round."""
        infection_date: dict = defaultdict(int)
        infection_date[(0, 0)] = 0
        grid = [["X", "."]]
        # Infect (0,1) on num_days=3; infection_date[(0,1)] must be set to 3
        run_infection(grid, T=1, D=NO_IMMUNITY_D, infection_date=infection_date, num_days=3)
        assert infection_date[(0, 1)] == 3, (
            "infection_date for a newly infected cell must be set to the current num_days"
        )

    def test_part_1_late_infected_cell_converts_at_correct_day(self) -> None:
        """In a full part_1 run, a cell infected on a later round must not convert early.

        Grid: [["X",".","."]],  T=1, D=2.
        Trace (with correct infection_date tracking):
          num_days=0: (0,1) infected, infection_date[(0,1)]=0          → num_days=1
          num_days=1: (0,2) infected, infection_date[(0,2)]=1          → num_days=2
          num_days=2: (0,0) age=2≥2→I, (0,1) age=2≥2→I, (0,2) age=1<2→X → num_days=3
          num_days=3: (0,2) age=3-1=2≥2→I                             → num_days=4
          num_days=4: no change → return 4

        Without correct tracking (old bug, infection_date always 0):
          num_days=2: (0,2) also age=2≥2→I (wrong) → returns 3 instead.
        """
        grid = [["X", ".", "."]]
        days = part_1(grid, T=1, D=2)
        assert days == 4, (
            "Expected 4 days: (0,2) was infected on day 1 and must live until day 3, "
            "not convert early at day 2 as if infected on day 0"
        )
