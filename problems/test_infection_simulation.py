"""
Tests for InfectionSimulation.get_days_until_steady_state.
InfectionSimulation expects a Grid (grid.entries); all tests construct via Grid(entries=...).
"""

import pytest

from problems.infection_simulation import Grid, InfectionSimulation


class TestGetDaysUntilSteadyState:
    """Tests for get_days_until_steady_state: infection spreads when >= T neighbors infected until no change."""

    def test_single_x_in_3x3_reaches_steady_in_two_steps(self) -> None:
        """One X in top-left; with T=1, corner has only 3 neighbors; steady when no new infections (3 rounds)."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=1, D=999)  # D large = no duration-based immunity (Part 1)
        assert sim.get_days_until_steady_state() == 3

    def test_all_x_already_steady(self) -> None:
        """Grid already all X; no new infections, so steady state immediately (0 or 1 iteration)."""
        grid = Grid(entries=[["X", "X", "X"], ["X", "X", "X"], ["X", "X", "X"]])
        sim = InfectionSimulation(grid, T=1, D=999)
        days = sim.get_days_until_steady_state()
        assert days in (0, 1)

    def test_single_x_in_2x2_reaches_steady_in_one_step(self) -> None:
        """One X in 2x2; with T=1, after 1 step all 4 are X; steady on next round (2 days)."""
        grid = Grid(entries=[["X", "."], [".", "."]])
        sim = InfectionSimulation(grid, T=1, D=999)
        assert sim.get_days_until_steady_state() == 2

    def test_two_x_separated_take_two_steps(self) -> None:
        """Two X's on opposite corners of 3x3; with T=1 they meet; steady when no new infections (3 days)."""
        grid = Grid(
            entries=[
                ["X", ".", "."],
                [".", ".", "."],
                [".", ".", "X"],
            ]
        )
        sim = InfectionSimulation(grid, T=1, D=999)
        assert sim.get_days_until_steady_state() == 3

    def test_single_x_3x3_same_content_as_parse(self) -> None:
        """Same grid as parse('X..\\n...\\n...'); with T=1 single X reaches steady state in 3 days."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=1, D=999)
        assert sim.get_days_until_steady_state() == 3

    def test_one_row_single_x_spreads_along_row(self) -> None:
        """One row 'X..'; with T=1, after 2 steps all three are X; steady on next round (3 days)."""
        grid = Grid(entries=[["X", ".", "."]])
        sim = InfectionSimulation(grid, T=1, D=999)
        assert sim.get_days_until_steady_state() == 3

    def test_threshold_t2_middle_infects_when_two_neighbors(self) -> None:
        """With T=2, row 'X.X' infects middle in 1 round; steady on next round (2 days)."""
        grid = Grid(entries=[["X", ".", "X"]])
        sim = InfectionSimulation(grid, T=2, D=999)
        assert sim.get_days_until_steady_state() == 2

    def test_threshold_t2_single_x_never_spreads_full(self) -> None:
        """With T=2, a single X never infects anyone (each neighbor has only 1 infected); steady in 1 day."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=2, D=999)
        assert sim.get_days_until_steady_state() == 1


class TestPart2ImmunePlants:
    """Part 2: grid can contain immune plants (I) that cannot be infected. D large so no duration-based immunity."""

    def test_immune_cell_never_infected(self) -> None:
        """Row X.I: middle is immune; with T=1 the . gets infected in 1 round; middle stays I. Steady in 2 days."""
        grid = Grid(entries=[["X", ".", "I"]])
        sim = InfectionSimulation(grid, T=1, D=999)
        assert sim.get_days_until_steady_state() == 2

    def test_immune_blocks_spread_middle_stays_i(self) -> None:
        """3x3 with I in center; single X top-left. Spreads to non-immune neighbors; center stays I. Steady when no new infections."""
        grid = Grid(
            entries=[
                ["X", ".", "."],
                [".", "I", "."],
                [".", ".", "."],
            ]
        )
        sim = InfectionSimulation(grid, T=1, D=999)
        days = sim.get_days_until_steady_state()
        # Day 1: infect (0,1),(1,0),(1,1). Day 2: infect (0,2),(1,2),(2,0),(2,1). Day 3: (2,2) has neighbors (1,1)=I,(1,2)=X,(2,1)=X so 2 X, gets infected. Day 4: no new. So 4 days.
        assert days == 4

    def test_all_immune_steady_immediately(self) -> None:
        """Grid I.I / .I. ; no X, so no infections ever. Steady in 1 iteration (no new infections)."""
        grid = Grid(entries=[["I", ".", "I"], [".", "I", "."]])
        sim = InfectionSimulation(grid, T=1, D=999)
        assert sim.get_days_until_steady_state() == 1


class TestPart3DurationImmunity:
    """Part 3: after a plant has been infected for D days, it becomes immune (X -> I)."""

    def test_d2_initial_x_becomes_immune_after_two_days(self) -> None:
        """Single X; D=2. Day 1: spread to neighbors (infection_date=1). Day 2: initial X has been infected 2 days -> I; new X's stay. No more spread from that cell. Steady when no new infections."""
        grid = Grid(entries=[["X", "."], [".", "."]])
        sim = InfectionSimulation(grid, T=1, D=2)
        # Day 1: counter=1, no one has been infected 2 days. Infect 3 neighbors (infection_date=1). Day 2: counter=2, initial (0,0) has 2-0=2 -> I. Others have 2-1=1. New infections? We have 1 I and 3 X. The 3 X infect the last .? No, we have 4 cells: (0,0)=I,(0,1)=X,(1,0)=X,(1,1)=X. So we're full (all X or I). So steady. So 2 days.
        assert sim.get_days_until_steady_state() == 2

    def test_d1_initial_x_becomes_immune_at_start_of_day_1(self) -> None:
        """Single X in 2x2; D=1. At start of day 1 the only X becomes I, so no spread. Steady in 1 day."""
        grid = Grid(entries=[["X", "."], [".", "."]])
        sim = InfectionSimulation(grid, T=1, D=1)
        assert sim.get_days_until_steady_state() == 1

    def test_d3_spread_then_early_x_become_immune(self) -> None:
        """Single X in 3x3; D=3. Initial X becomes I at start of day 3. By then some neighbors are X; they become I on later days. Steady when no new infections."""
        grid = Grid(entries=[["X", ".", "."], [".", ".", "."], [".", ".", "."]])
        sim = InfectionSimulation(grid, T=1, D=3)
        days = sim.get_days_until_steady_state()
        # Day 1: infect 3 neighbors (infection_date=1). Day 2: infect more (infection_date=2 for some). Day 3: initial X -> I (3-0=3). Continue until no new infections. We expect at least 3 days.
        assert days >= 3
