"""
Tests for InfectionSimulation.get_days_until_steady_state.
InfectionSimulation expects a Grid (grid.entries); all tests construct via Grid(entries=...).
"""
import pytest

from problems.infection_simulation import Grid, InfectionSimulation


class TestGetDaysUntilSteadyState:
    """Tests for get_days_until_steady_state: infection spreads when >= T neighbors infected until no change."""

    def test_single_x_in_3x3_reaches_steady_in_two_steps(self) -> None:
        """One X in top-left; with T=1, corner has only 3 neighbors so 2 steps to fill 3x3."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=1)
        assert sim.get_days_until_steady_state() == 2

    def test_all_x_already_steady(self) -> None:
        """Grid already all X; no new infections, so steady state immediately (0 or 1 iteration)."""
        grid = Grid(entries=[["X", "X", "X"], ["X", "X", "X"], ["X", "X", "X"]])
        sim = InfectionSimulation(grid, T=1)
        days = sim.get_days_until_steady_state()
        assert days in (0, 1)

    def test_single_x_in_2x2_reaches_steady_in_one_step(self) -> None:
        """One X in 2x2; with T=1, after 1 step all 4 are X."""
        grid = Grid(entries=[["X", "."], [".", "."]])
        sim = InfectionSimulation(grid, T=1)
        assert sim.get_days_until_steady_state() == 1

    def test_two_x_separated_take_two_steps(self) -> None:
        """Two X's on opposite corners of 3x3; with T=1 they meet after 2 steps (center fills at step 2)."""
        grid = Grid(
            entries=[
                ["X", ".", "."],
                [".", ".", "."],
                [".", ".", "X"],
            ]
        )
        sim = InfectionSimulation(grid, T=1)
        assert sim.get_days_until_steady_state() == 2

    def test_single_x_3x3_same_content_as_parse(self) -> None:
        """Same grid as parse('X..\\n...\\n...'); with T=1 single X reaches steady state in 2 days."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=1)
        assert sim.get_days_until_steady_state() == 2

    def test_one_row_single_x_spreads_along_row(self) -> None:
        """One row 'X..'; with T=1, after 2 steps all three are X."""
        grid = Grid(entries=[["X", ".", "."]])
        sim = InfectionSimulation(grid, T=1)
        assert sim.get_days_until_steady_state() == 2

    def test_threshold_t2_middle_infects_when_two_neighbors(self) -> None:
        """With T=2, a cell needs at least 2 infected neighbors. Row 'X.X' infects middle in 1 day."""
        grid = Grid(entries=[["X", ".", "X"]])
        sim = InfectionSimulation(grid, T=2)
        assert sim.get_days_until_steady_state() == 1

    def test_threshold_t2_single_x_never_spreads_full(self) -> None:
        """With T=2, a single X never infects anyone (each neighbor has only 1 infected); steady in 1 day."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=2)
        assert sim.get_days_until_steady_state() == 1
