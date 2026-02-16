"""
Tests for CanonicalTrack and parse_rhythm (problems/beats.py).
"""

import pytest

from problems.beats import CanonicalTrack, parse_rhythm


class TestCanonicalTrackGetNote:
    """Tests for CanonicalTrack.get_note class method."""

    def test_duration_half(self):
        assert CanonicalTrack.get_note("a", 4, 2) == "a2"

    def test_duration_quarter(self):
        assert CanonicalTrack.get_note("a", 4, 1) == "a4"

    def test_duration_whole(self):
        assert CanonicalTrack.get_note("kick", 8, 8) == "kick1"


class TestCanonicalTrackNotes:
    """Tests for CanonicalTrack.__init__ and .notes."""

    def test_single_hit_at_start(self):
        t = CanonicalTrack("a 1 0 0 0")
        assert t.notes == ["a1", CanonicalTrack.padding, CanonicalTrack.padding, CanonicalTrack.padding]

    def test_single_hit_at_end(self):
        t = CanonicalTrack("a 0 0 0 1")
        assert t.notes == [CanonicalTrack.padding] * 3 + ["a4"]

    def test_two_hits_mid_gap(self):
        t = CanonicalTrack("a 1 0 1")
        assert t.notes == ["a1", CanonicalTrack.padding, "a3"]

    def test_example_from_docstring(self):
        t = CanonicalTrack("a 1 0 1 1")
        assert t.notes == ["a2", CanonicalTrack.padding, "a4", "a4"]

    def test_all_ones(self):
        t = CanonicalTrack("hat 1 1 1 1")
        assert t.notes == ["hat4", "hat4", "hat4", "hat4"]

    def test_all_zeros(self):
        t = CanonicalTrack("x 0 0 0")
        assert t.notes == []

    def test_kick_pattern(self):
        t = CanonicalTrack("kick 1 0 0 0 1 0 0 0")
        assert t.notes == [
            "kick2", CanonicalTrack.padding, CanonicalTrack.padding, CanonicalTrack.padding,
            "kick2", CanonicalTrack.padding, CanonicalTrack.padding, CanonicalTrack.padding,
        ]

    def test_leading_zeros_then_hit(self):
        t = CanonicalTrack("b 0 0 1 0")
        assert t.notes == [CanonicalTrack.padding, CanonicalTrack.padding, "b2", CanonicalTrack.padding]


class TestParseRhythm:
    """Tests for parse_rhythm."""

    def test_single_track(self):
        assert parse_rhythm(["a 1 0 1 1"]) == "a2 a4 a4"

    def test_two_tracks_example(self):
        assert parse_rhythm(["a 1 0 1 1", "b 0 0 1 0"]) == "a2 a4 b2 a4"

    def test_kick_and_hat(self):
        result = parse_rhythm(["kick 1 0 0 0 1 0 0 0", "hat 1 1 1 1 1 1 1 1"])
        assert result == "hat8 kick2 hat8 hat8 hat8 hat8 kick2 hat8 hat8 hat8"

    def test_two_tracks_same_length_all_ones(self):
        assert parse_rhythm(["x 1 1", "y 1 1"]) == "x2 y2 x2 y2"
