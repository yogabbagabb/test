import pytest
from oa.beats_2 import (
    get_note_duration,
    get_single_instrument_beat,
    get_total_duration,
    process_multiple_beats,
    process_multiple_beats_alphabetical,
)


# --- get_total_duration ---

def test_total_duration_basic():
    assert get_total_duration("a 1 0 1 1") == 4

def test_total_duration_eight():
    assert get_total_duration("kick 1 0 0 0 1 0 0 0") == 8

def test_total_duration_single():
    assert get_total_duration("a 1") == 1


# --- get_note_duration ---

def test_note_duration_half():
    beats = ["a", "1", "0", "1", "1"]
    assert get_note_duration(beats, 1) == 2  # "1 0" → duration 2

def test_note_duration_quarter():
    beats = ["a", "1", "0", "1", "1"]
    assert get_note_duration(beats, 3) == 1  # "1" followed by "1" → duration 1

def test_note_duration_whole():
    beats = ["a", "1", "0", "0", "0"]
    assert get_note_duration(beats, 1) == 4

def test_note_duration_zero_on_sustain():
    beats = ["a", "1", "0", "1", "1"]
    assert get_note_duration(beats, 2) == 0  # sustain slot, not an onset


# --- get_single_instrument_beat (Part 1 core) ---

def test_mixed_half_and_quarters():
    # From problem spec: "a 1 0 1 1" → ["a2", "a4", "a4"]
    assert get_single_instrument_beat("a 1 0 1 1") == ["a2", "a4", "a4"]

def test_all_quarters():
    assert get_single_instrument_beat("a 1 1 1 1") == ["a4", "a4", "a4", "a4"]

def test_two_halves():
    assert get_single_instrument_beat("a 1 0 1 0") == ["a2", "a2"]

def test_whole_note():
    assert get_single_instrument_beat("a 1 0 0 0") == ["a1"]

def test_single_note():
    # 1 beat total, 1 beat duration → value 1
    assert get_single_instrument_beat("a 1") == ["a1"]

def test_kick_half_notes():
    # From Case 2: total=8, each note lasts 4 → 8/4=2
    assert get_single_instrument_beat("kick 1 0 0 0 1 0 0 0") == ["kick2", "kick2"]

def test_hat_eighths():
    # From Case 2: total=8, each note lasts 1 → 8/1=8
    assert get_single_instrument_beat("hat 1 1 1 1 1 1 1 1") == ["hat8", "hat8", "hat8", "hat8", "hat8", "hat8", "hat8", "hat8"]

def test_leading_rest():
    # Track B from Case 1: "b 0 0 1 0" → only one note, duration 2, value 4/2=2
    assert get_single_instrument_beat("b 0 0 1 0") == ["b2"]

def test_multi_char_instrument_name():
    assert get_single_instrument_beat("snare 1 0 0 0 0 0 0 0") == ["snare1"]

def test_sixteenth_notes():
    # 16 beats, all onsets → each lasts 1 beat → 16/1=16
    track = "a " + " ".join(["1"] * 16)
    assert get_single_instrument_beat(track) == ["a16"] * 16

def test_note_at_end_of_track():
    # Last note extends to end of string
    assert get_single_instrument_beat("a 1 0 0 1") == ["a1", "a4"]


# --- process_multiple_beats (Part 2) ---

def test_part2_case1():
    # From spec Case 1
    assert process_multiple_beats(["a 1 0 1 1", "b 0 0 1 0"]) == "a2 a4 b2 a4"

def test_part2_case2_complex_polyphony():
    # From spec Case 2: at beat 0 and 4, hat comes before kick alphabetically
    assert process_multiple_beats(["kick 1 0 0 0 1 0 0 0", "hat 1 1 1 1 1 1 1 1"]) == \
        "hat8 kick2 hat8 hat8 hat8 hat8 kick2 hat8 hat8 hat8"

def test_part2_single_track():
    assert process_multiple_beats(["a 1 0 1 1"]) == "a2 a4 a4"

def test_part2_no_overlap():
    # Notes never start simultaneously
    assert process_multiple_beats(["a 1 0 0 0", "b 0 0 1 0"]) == "a1 b2"

def test_part2_all_simultaneous():
    # All notes start at beat 0, alphabetical order; total=2, duration=1 → value 2
    assert process_multiple_beats(["b 1 1", "a 1 1"]) == "a2 b2 a2 b2"

def test_part2_alphabetical_tiebreak():
    # total=2, each note spans 2 beats → value 2/2=1
    assert process_multiple_beats(["z 1 0", "a 1 0"]) == "a1 z1"


# --- process_multiple_beats_alphabetical (Part 3) ---

def test_part3_case1():
    # a=4 and b=2 at beat 2 — different values, not grouped; sorted by value ascending
    assert process_multiple_beats_alphabetical(["a 1 0 1 1", "b 0 0 1 0"]) == "a2 b2 a4 a4"

def test_part3_case2_complex_polyphony():
    # hat=8 and kick=2 at beats 0 and 4 — different values, not grouped; kick2 before hat8 (2 < 8)
    assert process_multiple_beats_alphabetical(["kick 1 0 0 0 1 0 0 0", "hat 1 1 1 1 1 1 1 1"]) == \
        "kick2 hat8 hat8 hat8 hat8 kick2 hat8 hat8 hat8 hat8"

def test_part3_no_simultaneous():
    # No simultaneous onsets → same as Part 2
    assert process_multiple_beats_alphabetical(["a 1 0 0 0", "b 0 0 1 0"]) == "a1 b2"

def test_part3_same_value_grouped():
    # total=2, each note spans 2 beats → value 1; both same value → grouped
    assert process_multiple_beats_alphabetical(["b 1 0", "a 1 0"]) == "[a,b]1"

def test_part3_single_track():
    # Single track → no grouping possible
    assert process_multiple_beats_alphabetical(["a 1 0 1 1"]) == "a2 a4 a4"
